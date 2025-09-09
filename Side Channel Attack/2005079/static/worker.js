/* Find the cache line size by running `getconf -a | grep CACHE` */
// const LINESIZE = 64;
const LINESIZE = 128; // cache line size in bytes
/* Find the L3 size by running `getconf -a | grep CACHE` */
// const LLCSIZE = 32 * 1024 * 1024;
const LLCSIZE = 4 * 1024 * 1024; // 4 MB in bytes

/* Collect traces for 10 seconds; you can vary this */
const TIME = 10000;
/* Collect traces every 10ms; you can vary this */
const P = 10;

function sweep(P) {
  /*
   * Implement this function to run a sweep of the cache.
   * 1. Allocate a buffer of size LLCSIZE.
   * 2. Read each cache line (read the buffer in steps of LINESIZE).
   * 3. Count the number of times each cache line is read in a time period of P milliseconds.
   * 4. Store the count in an array of size K, where K = TIME / P.
   * 5. Return the array of counts.
   */
  const buffer = new Uint8Array(LLCSIZE);
  const counts = [];
  const iterations = Math.floor(TIME / P);

  for (let k = 0; k < iterations; k++) {
    let count = 0;
    let start = performance.now();
    while (performance.now() - start < P) {
      // Perform a full sweep of the buffer stepping by LINESIZE
      for (let i = 0; i < buffer.length; i += LINESIZE) {
        buffer[i] = (buffer[i] + 1) % 256; // simple operation to prevent optimization
      }
      count++;
    }
    counts.push(count);
  }

  return counts;
}

self.addEventListener("message", function (e) {
  /* Call the sweep function and return the result */
  if (e.data.cmd === "startSweep") {
    const P = e.data.P;
    const counts = sweep(P);
    self.postMessage({ cmd: "sweepResult", counts: counts });
  }
});
