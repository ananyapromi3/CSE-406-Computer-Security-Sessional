function app() {
  return {
    /* This is the main app object containing all the application state and methods. */
    // The following properties are used to store the state of the application

    // results of cache latency measurements
    latencyResults: null,
    // local collection of trace data
    traceData: [],
    // Local collection of heapmap images
    heatmaps: [],

    // Current status message
    status: "",
    // Is any worker running?
    isCollecting: false,
    // Is the status message an error?
    statusIsError: false,
    // Show trace data in the UI?
    showingTraces: false,

    // Collect latency data using warmup.js worker
    async collectLatencyData() {
      this.isCollecting = true;
      this.status = "Collecting latency data...";
      this.latencyResults = null;
      this.statusIsError = false;
      this.showingTraces = false;

      try {
        // Create a worker
        let worker = new Worker("static/warmup.js");

        // Start the measurement and wait for result
        const results = await new Promise((resolve) => {
          worker.onmessage = (e) => resolve(e.data);
          worker.postMessage("start");
        });

        // Update results
        this.latencyResults = results;
        this.status = "Latency data collection complete!";

        // Terminate worker
        worker.terminate();
      } catch (error) {
        console.error("Error collecting latency data:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
      } finally {
        this.isCollecting = false;
      }
    },

    // Collect trace data using worker.js and send to backend
    async collectTraceData() {
      /*
       * Implement this function to collect trace data.
       * 1. Create a worker to run the sweep function.
       * 2. Collect the trace data from the worker.
       * 3. Send the trace data to the backend for temporary storage and heatmap generation.
       * 4. Fetch the heatmap from the backend and add it to the local collection.
       * 5. Handle errors and update the status.
       */
      this.isCollecting = true;
      this.status = "Collecting trace data...";
      this.statusIsError = false;

      try {
        const worker = new Worker("worker.js");
        const P = 10;

        worker.onmessage = async (e) => {
          if (e.data.cmd === "sweepResult") {
            const traceData = e.data.counts;
            this.traceData.push(traceData);

            try {
              const response = await fetch("/collect_trace", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ trace: traceData }),
              });

              const data = await response.json();

              // Show heatmap image
              const img = document.createElement("img");
              img.src = `data:image/png;base64,${data.image_base64}`;
              img.alt = "Heatmap";
              img.style.width = "100%";
              img.style.maxWidth = "1000px";

              this.heatmaps.push(img.src);

              const heatmapCard = document.createElement("div");
              heatmapCard.className = "heatmap-card";
              heatmapCard.style.marginTop = "1rem";
              heatmapCard.style.marginBottom = "1rem";
              heatmapCard.style.border = "0px solid #ccc";
              heatmapCard.style.padding = "0rem";
              heatmapCard.style.borderRadius = "0px";
              heatmapCard.style.backgroundColor = "#14161F";

              // const title = document.createElement("h4");
              // title.innerText = `Heatmap ${this.heatmaps.length}`;
              // title.style.margin = "0 0 0.5rem 0";

              // heatmapCard.appendChild(title);
              heatmapCard.appendChild(img);

              document
                .getElementById("heatmap-container")
                .appendChild(heatmapCard);

              this.status = "Trace collection and heatmap generation complete!";
            } catch (err) {
              console.error("Error sending trace to backend:", err);
              this.status = "Error sending trace to backend.";
              this.statusIsError = true;
            }

            worker.terminate();
            this.isCollecting = false;
          }
        };

        worker.postMessage({ cmd: "startSweep", P: P });
      } catch (error) {
        console.error("Error collecting trace data:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
        this.isCollecting = false;
      }
    },

    // Download the trace data as JSON (array of arrays format for ML)
    async downloadTraces() {
      /*
       * Implement this function to download the trace data.
       * 1. Fetch the latest data from the backend API.
       * 2. Create a download file with the trace data in JSON format.
       * 3. Handle errors and update the status.
       */
      this.status = "Preparing trace data download...";
      this.statusIsError = false;

      try {
        const response = await fetch("/download_traces");
        if (!response.ok) throw new Error("Failed to fetch trace data.");

        const data = await response.json();

        // Create a JSON blob and download
        const blob = new Blob([JSON.stringify(data, null, 2)], {
          type: "application/json",
        });

        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "trace_data.json";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        this.status = "Trace data downloaded successfully.";
      } catch (error) {
        console.error("Error downloading traces:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
      }
    },

    // Clear all results from the server
    async clearResults() {
      /*
       * Implement this function to clear all results from the server.
       * 1. Send a request to the backend API to clear all results.
       * 2. Clear local copies of trace data and heatmaps.
       * 3. Handle errors and update the status.
       */
      this.status = "Clearing results...";
      this.statusIsError = false;

      try {
        const response = await fetch("/clear_results", {
          method: "POST",
        });

        if (!response.ok) throw new Error("Failed to clear results on server.");

        // Clear local state
        this.latencyResults = null;
        this.traceData = [];
        this.heatmaps = [];

        const heatmapContainer = document.getElementById("heatmap-container");
        if (heatmapContainer) {
          heatmapContainer.innerHTML = "";
        }

        this.status = "All results cleared successfully.";
      } catch (error) {
        console.error("Error clearing results:", error);
        this.status = `Error: ${error.message}`;
        this.statusIsError = true;
      }
    },
  };
}
