# [Professor Dev] Forms for bugs, assignments and grading submissions
from django import forms
from django.db.models import Q
from pathlib import PurePosixPath
import re
from zipfile import BadZipFile, ZipFile

from core.models import AgentCredential, Assignment, Bug, StudyGroup, Submission
from core.projects import ProjectError, validate_project, validate_hidden_tests, verification_files

LANGUAGES = [("python", "Python 3"), ("javascript", "JavaScript / Node.js")]


def read_project_zip(upload):
    if not upload.name.lower().endswith(".zip"):
        raise forms.ValidationError("Choose a .zip project archive.")
    if upload.size > 5_000_000:
        raise forms.ValidationError("The ZIP exceeds 5 MB.")
    files = {}
    try:
        with ZipFile(upload) as archive:
            entries = archive.infolist()
            if len(entries) > 100 or sum(info.file_size for info in entries) > 5_000_000:
                raise forms.ValidationError("Use at most 100 files and 5 MB of expanded content.")
            for info in entries:
                path = PurePosixPath(info.filename)
                if (
                    path.is_absolute() or ".." in path.parts or "\\" in info.filename
                    or ":" in info.filename
                    or ((info.external_attr >> 16) & 0o170000) == 0o120000
                ):
                    raise forms.ValidationError("Use relative paths and regular files in the ZIP.")
                if info.is_dir():
                    continue
                name = str(path)
                if name in files:
                    raise forms.ValidationError("The ZIP contains duplicate file paths.")
                if any(part in (".git", ".env", "__pycache__", "node_modules") for part in path.parts):
                    raise forms.ValidationError("Remove secrets, Git data and generated dependencies from the ZIP.")
                files[name] = archive.read(info).decode("utf-8")
    except (BadZipFile, UnicodeError, RuntimeError, NotImplementedError, OSError):
        raise forms.ValidationError("Upload a valid ZIP containing UTF-8 text files.")
    if not files:
        raise forms.ValidationError("The project is empty.")
    return files


def accessible_bugs(user):
    return Bug.objects.filter(Q(created_by=user) | Q(visibility=Bug.Visibility.PUBLIC))


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ("bug", "title", "instructions", "deadline")
        widgets = {
            "instructions": forms.Textarea(attrs={"rows": 3}),
            "deadline": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"},
            ),
        }
        help_texts = {"deadline": "Optional. Time zone: UTC. Results are visible after this time."}

    def __init__(self, *args, professor, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["bug"].queryset = accessible_bugs(professor).order_by("title")


class DeadlineForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ("deadline",)
        widgets = {
            "deadline": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"},
            ),
        }


class ExerciseForm(forms.ModelForm):
    language = forms.ChoiceField(choices=LANGUAGES)
    project = forms.FileField(
        required=True, label="Project and visible sample tests (ZIP)", help_text="Include source and 3–4 sample tests students can inspect and run. Up to 5 MB and 100 text files.",
        widget=forms.ClearableFileInput(attrs={"accept": ".zip,application/zip"}),
    )
    hidden_tests = forms.FileField(required=False, label="Hidden verification tests (ZIP, optional)",
        help_text="Backend-only test files. They are never sent to student pages or VS Code. Python tests import your source module as usual.",
        widget=forms.ClearableFileInput(attrs={"accept": ".zip,application/zip"}))
    entry_file = forms.CharField(required=False, help_text="Optional when there is one source file or a main.py/main.js. Otherwise enter its path inside the ZIP.")
    dockerfile = forms.FileField(required=False, label="Dockerfile (optional)",
                                help_text="Dockerfile as UTF-8 text, up to 50 KB. Stored with the project; automatic image builds are not enabled.")

    class Meta:
        model = Bug
        fields = ("title", "description", "language", "difficulty")
        labels = {"description": "Description (optional)", "difficulty": "Difficulty (optional)"}
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_project(self):
        return read_project_zip(self.cleaned_data["project"])

    def clean_hidden_tests(self):
        upload = self.cleaned_data.get("hidden_tests")
        if not upload:
            return {}
        try:
            return validate_hidden_tests(read_project_zip(upload), self.cleaned_data.get("language"))
        except ProjectError as error:
            raise forms.ValidationError(str(error))

    def clean_dockerfile(self):
        upload = self.cleaned_data.get("dockerfile")
        if not upload:
            return ""
        name = PurePosixPath(upload.name).name.lower()
        if upload.size > 50_000 or not (name == "dockerfile" or name.startswith("dockerfile.") or name.endswith(".dockerfile")):
            raise forms.ValidationError("Use Dockerfile, Dockerfile.<name> or a .dockerfile file up to 50 KB.")
        try:
            content = upload.read().decode("utf-8-sig")
        except UnicodeError:
            raise forms.ValidationError("Use UTF-8 text.")
        if "\x00" in content or not re.search(r"^\s*FROM\s+\S+", content, re.MULTILINE | re.IGNORECASE):
            raise forms.ValidationError("Upload a Dockerfile containing a FROM instruction.")
        return content

    def clean(self):
        data = super().clean()
        files = data.get("project")
        if files and not data.get("entry_file"):
            extension = ".py" if data.get("language") == "python" else ".js"
            preferred = "main" + extension
            candidates = [name for name in files if name.endswith(extension)
                          and not PurePosixPath(name).name.startswith("test")
                          and not name.endswith((".test.js", ".spec.js"))
                          and not any(part in ("tests", "test") for part in PurePosixPath(name).parts)]
            if preferred in files:
                data["entry_file"] = preferred
            elif len(candidates) == 1:
                data["entry_file"] = candidates[0]
        if not data.get("difficulty"):
            data["difficulty"] = Bug.Difficulty.EASY
        if files is not None and data.get("entry_file") not in files:
            self.add_error("entry_file", "Choose a file that exists in the uploaded project.")
        elif files is not None:
            try:
                validate_project(files, data["entry_file"])
                verification_files(Bug(project_files=files, entry_file=data["entry_file"], language=data.get("language", ""), hidden_tests=data.get("hidden_tests", {})))
            except ProjectError as error:
                self.add_error("project", str(error))
        return data


class GenerateForm(forms.Form):
    prompt = forms.CharField(max_length=5000, widget=forms.Textarea(attrs={"rows": 5}))
    language = forms.ChoiceField(choices=LANGUAGES)
    visible_test_count = forms.IntegerField(min_value=1, max_value=10, initial=3, required=False,
        label="Visible sample tests", help_text="Recommended: 3–4 examples available to students.")
    test_count = forms.IntegerField(min_value=1, max_value=30, initial=5, label="Hidden verification tests")

    def clean_visible_test_count(self):
        return self.cleaned_data.get("visible_test_count") or 3


class KeyForm(forms.Form):
    provider = forms.ChoiceField(choices=AgentCredential.Provider.choices)
    endpoint = forms.URLField(required=False, max_length=500, label="API endpoint (optional)",
        help_text="Your existing OpenAI-compatible HTTPS chat completions endpoint. Leave empty for the provider default.")
    model = forms.CharField(required=False, max_length=100, label="Model (optional)")
    key = forms.CharField(
        required=False, max_length=512, strip=True,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Save a new key to replace yours. Save an empty field to use the platform default.",
    )

    def clean_endpoint(self):
        endpoint = self.cleaned_data.get("endpoint", "")
        if endpoint:
            from student.ai import AIError, check_endpoint
            try:
                check_endpoint(endpoint)
            except (AIError, ValueError) as error:
                raise forms.ValidationError(str(error))
        return endpoint


class ExerciseDetailsForm(forms.ModelForm):
    class Meta:
        model = Bug
        fields = ("title", "description", "difficulty")
        labels = {"description": "Description (optional)", "difficulty": "Difficulty (optional)"}
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class CatalogAssignmentForm(forms.Form):
    group = forms.ModelChoiceField(queryset=StudyGroup.objects.none())
    deadline = forms.DateTimeField(required=False, widget=forms.DateTimeInput(attrs={"type": "datetime-local"}))

    def __init__(self, *args, professor, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["group"].queryset = StudyGroup.objects.filter(professor=professor, is_active=True)


class GradeForm(forms.ModelForm):
    """The professor's own grade for a counted submission (DEC-049: stored, never calculated)."""

    class Meta:
        model = Submission
        fields = ("grade", "feedback")
        widgets = {"feedback": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["grade"].required = True
        self.fields["grade"].min_value = 0
        self.fields["grade"].widget.attrs.update({"min": "0", "step": "0.01"})
        self.fields["feedback"].required = False

    def clean_grade(self):
        grade = self.cleaned_data["grade"]
        if grade is not None and grade < 0:
            raise forms.ValidationError("A grade cannot be negative.")
        return grade
