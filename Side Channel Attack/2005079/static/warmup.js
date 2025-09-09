/* Find the cache line size by running `getconf -a | grep CACHE` */
const LINESIZE = 128;

function median(values) {
  const sorted = values.slice().sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 === 0
    ? (sorted[mid - 1] + sorted[mid]) / 2
    : sorted[mid];
}

function readNlines(n) {
  /*
   * Implement this function to read n cache lines.
   * 1. Allocate a buffer of size n * LINESIZE.
   * 2. Read each cache line (read the buffer in steps of LINESIZE) 10 times.
   * 3. Collect total time taken in an array using `performance.now()`.
   * 4. Return the median of the time taken in milliseconds.
   */
  const buffer = new Uint8Array(n * LINESIZE);
  const repeats = 10;
  const timings = [];
  let dummy = 0;
  for (let t = 0; t < 5; t++) {
    const start = performance.now();

    for (let r = 0; r < repeats; r++) {
      for (let i = 0; i < buffer.length; i += LINESIZE) {
        dummy += buffer[i];
      }
    }
    const end = performance.now();
    timings.push(end - start);
  }
  self.dummyResult = dummy;
  return median(timings);
}

self.addEventListener("message", function (e) {
  if (e.data === "start") {
    const results = {};
    const values = [1, 10, 100, 1000, 10000, 100000, 1000000, 10000000];
    for (let n of values) {
      const time = readNlines(n);
      results[n] = time;
    }
    self.postMessage(results);
  }
});
