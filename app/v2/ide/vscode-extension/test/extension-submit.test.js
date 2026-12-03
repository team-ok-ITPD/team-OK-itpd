const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const Module = require("node:module");
const test = require("node:test");

test("the no-tests notice can submit the exercise", async (t) => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), "debug-gym-submit-"));
  t.after(() => fs.rmSync(folder, { recursive: true, force: true }));
  fs.mkdirSync(path.join(folder, ".debug-gym"));
  fs.writeFileSync(path.join(folder, "main.py"), "fixed = True\n");
  fs.writeFileSync(
    path.join(folder, ".debug-gym", "config.json"),
    JSON.stringify({
      server: "https://debug-gym.example",
      bug: 99,
      file: "main.py",
      tests: false,
      protocol: 3,
      token: "session-token",
    }),
  );

  const commands = new Map();
  const messages = [];
  let submittedRequest;
  const vscode = {
    EventEmitter: class {
      event() {}
      fire() {}
    },
    StatusBarAlignment: { Left: 1 },
    ThemeColor: class {},
    ThemeIcon: class {},
    commands: {
      async executeCommand() {},
      registerCommand(name, callback) {
        commands.set(name, callback);
        return { dispose() {} };
      },
    },
    window: {
      createTreeView() {
        return { dispose() {} };
      },
      createOutputChannel() {
        return { appendLine() {}, show() {}, dispose() {} };
      },
      createStatusBarItem() {
        return { show() {}, dispose() {} };
      },
      async showInformationMessage(...args) {
        messages.push(args);
        return messages.length === 1 ? "Submit" : undefined;
      },
      showWarningMessage() {},
    },
    workspace: {
      onDidChangeWorkspaceFolders() { return {dispose() {}}; },
      workspaceFolders: [{ uri: { fsPath: folder } }],
      async saveAll() {
        return true;
      },
    },
  };
  const originalLoad = Module._load;
  const originalFetch = global.fetch;
  Module._load = function load(request, parent, isMain) {
    return request === "vscode" ? vscode : originalLoad.call(this, request, parent, isMain);
  };
  global.fetch = async (url, options) => {
    submittedRequest = { url, options };
    return {
      ok: true,
      async json() {
        return { attempt: { id: 1, verified: false } };
      },
    };
  };

  try {
    const extension = require("../extension");
    extension.activate({ subscriptions: [], secrets: { async get() { return null; } } });
    await commands.get("debugGym.runTests")();
  } finally {
    Module._load = originalLoad;
    global.fetch = originalFetch;
  }

  assert.equal(messages[0][0], "This bug has no tests. Use the debugger to check your fix, then submit it.");
  assert.deepEqual(messages[0].slice(1), ["Submit"]);
  assert.equal(submittedRequest.url, "https://debug-gym.example/api/ide/submit/");
  assert.deepEqual(JSON.parse(submittedRequest.options.body), { bug: 99, code: "fixed = True\n" });
  assert.equal(messages[1][0], "Submitted. This exercise has no automated tests.");
});

test("author Save project includes hidden tests but excludes session credentials", async (t) => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), "debug-gym-author-"));
  t.after(() => fs.rmSync(folder, {recursive: true, force: true}));
  fs.mkdirSync(path.join(folder, ".debug-gym"));
  fs.mkdirSync(path.join(folder, "__verification__"));
  fs.writeFileSync(path.join(folder, "main.py"), "buggy = True\n");
  fs.writeFileSync(path.join(folder, "__verification__/test_hidden.py"), "def test_hidden(): assert False\n");
  fs.writeFileSync(path.join(folder, ".debug-gym/config.json"), JSON.stringify({
    server: "https://debug-gym.example", bug: 7, file: "main.py", protocol: 2,
    mode: "author", tests: true, token: "author-token", site: "https://debug-gym.example/professor/bugs/7/",
  }));
  const commands = new Map(), messages = [], buttons = [];
  let submitted;
  const vscode = {
    EventEmitter: class {event() {} fire() {}}, StatusBarAlignment: {Left: 1},
    ThemeColor: class {}, ThemeIcon: class {},
    commands: {async executeCommand() {}, registerCommand(name, fn) { commands.set(name,fn); return {dispose() {}}; }},
    window: {
      createTreeView() { return {dispose() {}}; },
      createOutputChannel() { return {appendLine() {}, show() {}, dispose() {}}; },
      createStatusBarItem() { const button={show() {},dispose() {}}; buttons.push(button); return button; },
      async showInformationMessage(message) {messages.push(message);},
      showWarningMessage() {}, showErrorMessage(message) {throw Error(message);},
    },
    workspace: {workspaceFolders:[{uri:{fsPath:folder}}],async saveAll() {return true;},
      onDidChangeWorkspaceFolders() {return {dispose() {}};}},
  };
  const originalLoad=Module._load, originalFetch=global.fetch;
  Module._load=function(request,parent,isMain) {return request==="vscode"?vscode:originalLoad.call(this,request,parent,isMain);};
  global.fetch=async (url, options) => {submitted={url,options};return {ok:true,async json(){return {saved:true,revision:2};}};};
  try {
    delete require.cache[require.resolve("../extension")];
    require("../extension").activate({subscriptions:[],secrets:{async get(){return null;}}});
    await commands.get("debugGym.submit")();
  } finally {Module._load=originalLoad;global.fetch=originalFetch;}
  const body=JSON.parse(submitted.options.body);
  assert.equal(body.files["__verification__/test_hidden.py"],"def test_hidden(): assert False\n");
  assert.equal(body.files[".debug-gym/config.json"],undefined);
  assert.equal(body.code,"buggy = True\n");
  assert.equal(buttons[1].text,"$(cloud-upload) Save project");
  assert.ok(messages.includes("Exercise project saved on Debug Gym."));
});
