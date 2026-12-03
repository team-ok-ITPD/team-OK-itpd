# [Backend Dev] Provider calls and encrypted personal credentials
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.views.decorators.debug import sensitive_variables

from .models import AgentCredential


class AgentError(ValueError):
    pass


def cipher():
    path = settings.DEBUG_GYM_KEY_FILE
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(Fernet.generate_key())
    return Fernet(path.read_bytes())


@sensitive_variables()
def save_key(user, key, provider=AgentCredential.Provider.PLATFORM, *, endpoint="", model=""):
    if provider not in AgentCredential.Provider.values:
        raise AgentError("Choose a supported provider.")
    if key:
        AgentCredential.objects.update_or_create(
            user=user, defaults={"encrypted_key": cipher().encrypt(key.encode()).decode(), "provider": provider,
                                 "endpoint": endpoint, "model": model},
        )
    else:
        AgentCredential.objects.filter(user=user).delete()


@sensitive_variables()
def api_credentials(user, *, with_config=False):
    record = AgentCredential.objects.filter(user=user).first()
    if record and record.encrypted_key:
        try:
            key = cipher().decrypt(record.encrypted_key.encode()).decode()
            return (key, record.provider, record.endpoint, record.model) if with_config else (key, record.provider)
        except (InvalidToken, ValueError):
            raise AgentError("Your stored API key cannot be read. Save it again in Settings.")
    if not settings.DEBUG_GYM_AGENT_KEY:
        raise AgentError("Add your API key in Settings or ask the administrator to configure the platform key.")
    pair = (settings.DEBUG_GYM_AGENT_KEY, AgentCredential.Provider.PLATFORM)
    return (*pair, "", "") if with_config else pair


def api_key(user):
    return api_credentials(user)[0]


@sensitive_variables()
def ask_agent(user, instruction, data):
    key, provider, personal_endpoint, personal_model = api_credentials(user, with_config=True)
    endpoint, model = settings.DEBUG_GYM_AGENT_URL, settings.DEBUG_GYM_AGENT_MODEL
    if provider == AgentCredential.Provider.OPENAI:
        endpoint = "https://api.openai.com/v1/chat/completions"
    elif provider == AgentCredential.Provider.OPENROUTER:
        endpoint = "https://openrouter.ai/api/v1/chat/completions"
        model = model if "/" in model else "openai/" + model
    elif provider != AgentCredential.Provider.PLATFORM:
        raise AgentError("Choose a supported provider in Settings.")
    transport = urlopen
    if personal_endpoint:
        from student.ai import AIError, check_endpoint, _opener
        try:
            check_endpoint(personal_endpoint)
        except (AIError, ValueError):
            raise AgentError("The saved API endpoint is invalid. Check Settings.")
        endpoint, transport = personal_endpoint, _opener.open
    model = personal_model or model
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": instruction + " Return a JSON object only."},
            {"role": "user", "content": json.dumps(data)},
        ],
        "response_format": {"type": "json_object"},
    }
    request = Request(
        endpoint, data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with transport(request, timeout=90) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise AgentError("The provider response exceeded the size limit.")
        result = json.loads(json.loads(raw)["choices"][0]["message"]["content"])
        if not isinstance(result, dict):
            raise ValueError()
        return result
    except HTTPError as error:
        messages = {
            400: "The provider rejected the request. Check the model and JSON response support.",
            401: "The provider rejected the API key. Check the saved credentials.",
            403: "The API key does not have access to this provider or model.",
            404: "The API endpoint or model was not found. Check Settings.",
            429: "The provider quota or rate limit was reached. Check available credits or try again later.",
        }
        raise AgentError(messages.get(error.code, "The provider is unavailable. Try again later.")) from None
    except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError):
        # Provider errors may contain a token or submitted code.
        raise AgentError("The agent could not complete the request. Check your key and try again.")
