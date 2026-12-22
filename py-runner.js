/* Runs Python inside the browser: Pyodide (CPython compiled to WebAssembly) in a
   background worker, so the page stays responsive and an endless loop can be stopped.

   PyRunner.warm()                 start loading Python early (optional)
   await PyRunner.run(code, stdin) → { program_output, program_error, compiler_error, status, timedOut }
                                     (same field names as a Wandbox response)
   run() rejects with err.unavailable = true if Python itself cannot be loaded.

   Python is downloaded from the jsDelivr CDN on first use (~6 MB) and then cached by the
   browser. numpy and other Pyodide packages are fetched only when the code imports them. */
const PyRunner = (() => {
  const CDN = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
  const TIME_LIMIT = 10;      // seconds per test
  const LOAD_LIMIT = 90;      // seconds to download Python or a package

  // Each run gets fresh globals, stdin, stdout and stderr. The file name and linecache entry
  // make tracebacks show the user's own source lines, and nothing of this harness.
  const HARNESS = `
import io, sys, linecache, traceback

class _Out(io.BytesIO):
    def write(self, b):
        if self.tell() > 2_000_000:
            raise RuntimeError("Output limit exceeded (2 MB)")
        return super().write(b)
    def close(self):
        pass     # keep the text readable after the wrappers around it are garbage-collected

_limit = sys.getrecursionlimit()

def _run(code, stdin):
    name = "solution.py"
    linecache.cache[name] = (len(code), None, code.splitlines(True), name)
    try:
        program = compile(code, name, "exec")
    except (SyntaxError, ValueError) as e:
        return "", "", "".join(traceback.format_exception_only(e)), False
    out, err = _Out(), _Out()
    saved = sys.stdin, sys.stdout, sys.stderr
    sys.stdin = io.TextIOWrapper(io.BytesIO(stdin.encode()), encoding="utf-8")
    sys.stdout = io.TextIOWrapper(out, encoding="utf-8", write_through=True)
    sys.stderr = io.TextIOWrapper(err, encoding="utf-8", write_through=True)
    failure = ""
    try:
        exec(program, {"__name__": "__main__", "__builtins__": __builtins__})
    except SystemExit as e:
        if e.code not in (None, 0):
            failure = f"SystemExit: {e.code}"
    except BaseException as e:
        failure = "".join(traceback.format_exception(type(e), e, e.__traceback__.tb_next))
    finally:
        sys.stdin, sys.stdout, sys.stderr = saved
        sys.setrecursionlimit(_limit)
    text = lambda b: b.getvalue().decode("utf-8", "replace")
    return text(out), text(err) + failure, "", bool(failure)
`;

  const WORKER = `
import { loadPyodide } from ${JSON.stringify(CDN + "pyodide.mjs")};
let run, py;
try {
  py = await loadPyodide({ indexURL: ${JSON.stringify(CDN)} });
  py.runPython(${JSON.stringify(HARNESS)});
  run = py.globals.get("_run");
  postMessage({ type: "ready" });
} catch (e) { postMessage({ type: "loadError", message: String(e && e.message || e) }); }
onmessage = async ({ data }) => {
  try { await py.loadPackagesFromImports(data.code); }
  catch (e) { /* unknown package or offline: the import itself reports the error */ }
  postMessage({ type: "started" });
  try {
    const r = run(data.code, data.stdin);
    const [out, err, syntax, failed] = r.toJs(); r.destroy();
    postMessage({ type: "done", out, err, syntax, failed });
  } catch (e) { postMessage({ type: "crash", message: String(e && e.message || e) }); }
};`;

  let worker = null, ready = null, onReply = null;

  function stop() {
    if (worker) worker.terminate();
    worker = ready = onReply = null;
  }

  function start() {
    if (ready) return ready;
    ready = new Promise((resolve, reject) => {
      const fail = (message) => {
        stop();
        reject(Object.assign(new Error(message), { unavailable: true }));
      };
      const timer = setTimeout(() => fail("timed out loading Python"), LOAD_LIMIT * 1000);
      try {
        // Chrome refuses blob: module workers on file:// pages, but accepts data: ones.
        const url = location.protocol === "file:"
          ? "data:text/javascript;charset=utf-8," + encodeURIComponent(WORKER)
          : URL.createObjectURL(new Blob([WORKER], { type: "text/javascript" }));
        worker = new Worker(url, { type: "module" });
      } catch (e) { clearTimeout(timer); return fail(e.message); }
      worker.onerror = (e) => { clearTimeout(timer); fail(e.message || "could not load Python"); };
      worker.onmessage = ({ data }) => {
        if (data.type === "ready") { clearTimeout(timer); resolve(); }
        else if (data.type === "loadError") { clearTimeout(timer); fail(data.message); }
        else if (onReply) onReply(data);
      };
    });
    return ready;
  }

  async function run(code, stdin) {
    await start();
    return new Promise((resolve) => {
      const finish = (r) => { clearTimeout(timer); onReply = null; resolve(r); };
      const result = (out, err, extra) =>
        ({ status: "0", program_output: out, program_error: err, compiler_error: "", ...extra });
      const expire = (message) => () => { stop(); finish(result("", message, { timedOut: true })); };
      let timer = setTimeout(expire("Timed out loading packages"), LOAD_LIMIT * 1000);
      onReply = (d) => {
        if (d.type === "started") {
          clearTimeout(timer);
          timer = setTimeout(expire(`Time limit exceeded (${TIME_LIMIT} s)`), TIME_LIMIT * 1000);
        } else if (d.type === "crash") {       // e.g. recursion too deep for the browser's stack
          stop();
          finish(result("", d.message, { status: "1" }));
        } else {
          finish(result(d.out, d.err, { status: d.syntax || d.failed ? "1" : "0", compiler_error: d.syntax }));
        }
      };
      worker.postMessage({ code, stdin });
    });
  }

  return { run, warm: () => { start().catch(() => { /* reported by run() */ }); } };
})();
