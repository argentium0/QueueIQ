export function poll(refresh, delay) {
  const controller = new AbortController();
  let timeout;

  async function run() {
    const shouldContinue = await refresh(controller.signal);
    if (!controller.signal.aborted && shouldContinue !== false) {
      timeout = window.setTimeout(run, delay);
    }
  }

  run();
  return () => {
    controller.abort();
    window.clearTimeout(timeout);
  };
}
