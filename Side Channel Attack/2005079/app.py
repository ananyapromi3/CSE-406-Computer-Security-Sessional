
import matplotlib.pyplot as plt
import glob
import os
import io
import base64
import numpy as np
from flask import Flask, request, jsonify, send_from_directory
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend for matplotlib


app = Flask(__name__)
storage_dir = 'trace_data'
os.makedirs(storage_dir, exist_ok=True)

stored_traces = []
stored_heatmaps = []


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('static', path)


@app.route('/collect_trace', methods=['POST'])
def collect_trace():
    """
    Implement the collect_trace endpoint to receive trace data from the frontend and generate a heatmap.
    1. Receive trace data from the frontend as JSON
    2. Generate a heatmap using matplotlib
    3. Store the heatmap and trace data in the backend temporarily
    4. Return the heatmap image and optionally other statistics to the frontend
    """
    data = request.get_json()
    trace = data.get('trace')

    if not trace or not isinstance(trace, list):
        return jsonify({'error': 'Invalid or missing trace data'}), 400

    trace = np.array(trace).flatten()
    # Store as list to keep JSON-serializable
    stored_traces.append(trace.tolist())

    # Compute stats
    min_val, max_val = trace.min(), trace.max()
    range_val = max_val - min_val
    num_samples = len(trace)
    stats_text = f"Min: {min_val}, Max: {max_val}, Range: {range_val}, Samples: {num_samples}"

    # Create figure
    fig, (ax1, ax2) = plt.subplots(
        2, 1,
        figsize=(10, 1.8),
        gridspec_kw={'height_ratios': [10, 1]},
        facecolor='#14161F'
    )

    # Heatmap (top)
    cmap = matplotlib.cm.inferno
    norm = matplotlib.colors.Normalize(vmin=min_val, vmax=max_val)
    ax1.imshow(trace.reshape(1, -1), aspect='auto', cmap=cmap, norm=norm)
    ax1.axis('off')

    # Stats (bottom)
    ax2.set_facecolor('#14161F')
    ax2.text(0.5, 0.5, stats_text, ha='center',
             va='center', fontsize=10, color='white')
    ax2.axis('off')

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)

    # Save to buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
    plt.close()
    buf.seek(0)

    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    stored_heatmaps.append(img_base64)

    return jsonify({
        'image_base64': img_base64,
        'trace': trace.tolist(),
        'stats': {
            'min': float(min_val),
            'max': float(max_val),
            'range': float(range_val),
            'samples': num_samples
        }
    })


@app.route('/clear_results', methods=['POST'])
def clear_results():
    """
    Implment a clear results endpoint to reset stored data.
    1. Clear stored traces and heatmaps
    2. Return success/error message
    """
    try:
        stored_traces.clear()
        stored_heatmaps.clear()

        # Delete all files in storage_dir
        for file_path in glob.glob(os.path.join(storage_dir, '*')):
            os.remove(file_path)

        return jsonify({'status': 'success', 'message': 'All results cleared.'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# Additional endpoints can be implemented here as needed.
@app.route('/download_traces', methods=['GET'])
def download_traces():
    """
    Serve the saved trace data as JSON.
    """
    all_data = []
    # Iterate in reverse order to return newest first
    for trace, heatmap in zip(reversed(stored_traces), reversed(stored_heatmaps)):
        all_data.append({'trace': trace, 'heatmap': heatmap})

    if not all_data:
        return jsonify({'error': 'No trace data available.'}), 404

    return jsonify(all_data)


@app.route('/api/get_results', methods=['GET'])
def get_results():
    """
    Serve collected trace data to the automation script (collect.py).
    """
    return jsonify({'traces': stored_traces})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)
