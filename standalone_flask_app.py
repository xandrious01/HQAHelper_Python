"""
HighQA URL Generator - Standalone Jupyter Script

This script can be run directly in a Jupyter notebook cell.
It starts a Flask server in the background and displays the app.

Usage:
1. Copy this entire script into a Jupyter notebook cell
2. Run the cell
3. Click the link or use the IFrame to access the app
"""

from threading import Thread
from flask import Flask, render_template_string, request, jsonify
import time

# Create Flask app
app = Flask(__name__)

# Constants
BASE_URL = "https://highqaim:4085/dims/?"
MULTI_BASE_URL = "https://highqaim:4085/dimsmulti/?"

# HTML Template (embedded)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
   <meta charset="UTF-8">
   <meta name="viewport" content="width=device-width, initial-scale=1.0">
   <title>HighQA URL Generator</title>
   <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet">
   <style>
       body { background-color: #30393D; }
       * { color: white; }
       .output-link { color: red; }
       #sampleInput, #singleSample, #multiFormFirst, #multiFormLast { width: 150px; }
       #errorMsg { color: red; }
   </style>
</head>
<body id="body">
    <div class="container m-5 p-1">
        <div class="header row p-3 mt-5">
            <h3>This tool can help you generate HighQA URLs for faster navigation.</h3>
            <h4 class="mt-3">Make sure you are currently logged into HighQA.</h4>
        </div>
        <div class="row p-3 mt-4">
            <div>
                <label for="urlInput" class="form-label">Please input the url for a single sample check:</label>
                <input type="text" id="urlInput" class="form-control">
            </div>
            <div class="col-sm">
                <label for="sampleInput" class="form-label">Sample number for the provided url:</label>
                <input type="number" id="sampleInput" class="form-control">
            </div>
            <div class="col-sm">
                <button id="resetButton" class="btn btn-dark mt-3">Clear All</button>
            </div>
        </div>
        <div class="invisible" id="errorMsg"><p>Please check your inputs and try again</p></div>
        
        <div class="row m-0">
            <div class="col">
                <div class="single-form-div">
                    <p>Single sample check:</p>
                    <form class="form" id="singleForm">
                        <label for="singleSample" class="form-label">Desired sample number:</label>
                        <input type="number" id="singleSample" class="form-control">
                        <button type="submit" class="btn btn-dark mt-3">Make my URL</button>    
                    </form>
                </div>
                <div class="output"><p id="singleFormOutput"></p></div>
            </div>
            <div class="col">
                <div class="multi-form-div">
                    <p>Multi-SN check (range):</p>
                    <form class="form" id="multiForm">
                        <label for="multiFormFirst" class="form-label">First sample number:</label>
                        <input type="number" id="multiFormFirst" class="form-control">
                        <label for="multiFormLast" class="form-label">Last sample number:</label>
                        <input type="number" id="multiFormLast" class="form-control">
                        <button type="submit" class="btn btn-dark mt-3">Make my URL</button>  
                    </form>
                </div>
                <div class="output"><p id="multiFormOutput"></p></div>
            </div>
        </div>
    </div>

    <script>
        const urlInput = document.getElementById("urlInput");
        const sampleInput = document.getElementById("sampleInput");
        const singleForm = document.getElementById("singleForm");
        const multiForm = document.getElementById("multiForm");
        const resetButton = document.getElementById("resetButton");

        window.onload = () => {
            const prevUrl = localStorage.getItem('url');
            if (prevUrl) urlInput.value = prevUrl;
            const prevSample = localStorage.getItem('sampleNum');
            if (prevSample) sampleInput.value = prevSample;
        }

        singleForm.addEventListener("submit", async function(e){
            e.preventDefault();
            checkHideError();
            const baseUrl = urlInput.value.trim();
            const baseSample = sampleInput.value;
            const targetSample = document.getElementById("singleSample").value;
            
            if (!baseUrl || !baseSample || !targetSample || parseInt(targetSample) < 1) {
                showErrorMsg();
                return;
            }
            saveToLocal(baseUrl, baseSample);
            
            try {
                const response = await fetch('/generate_single', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({base_url: baseUrl, base_sample: baseSample, target_sample: targetSample})
                });
                const data = await response.json();
                if (data.success) {
                    singleForm.reset();
                    updateUiSingle(data.sample, data.url);
                } else {
                    showErrorMsg();
                }
            } catch (error) {
                console.error('Error:', error);
                showErrorMsg();
            }
        });

        multiForm.addEventListener("submit", async function(e){
            e.preventDefault();
            checkHideError();
            const baseUrl = urlInput.value.trim();
            const baseSample = sampleInput.value;
            const rangeStart = document.getElementById("multiFormFirst").value;
            const rangeEnd = document.getElementById("multiFormLast").value;
            
            if (!baseUrl || !baseSample || !rangeStart || !rangeEnd || parseInt(rangeEnd) <= parseInt(rangeStart)) {
                showErrorMsg();
                return;
            }
            saveToLocal(baseUrl, baseSample);
            
            try {
                const response = await fetch('/generate_multi', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({base_url: baseUrl, base_sample: baseSample, range_start: rangeStart, range_end: rangeEnd})
                });
                const data = await response.json();
                if (data.success) {
                    multiForm.reset();
                    updateUiMulti(data.range_start, data.range_end, data.url);
                } else {
                    showErrorMsg();
                }
            } catch (error) {
                console.error('Error:', error);
                showErrorMsg();
            }
        });

        resetButton.addEventListener("click", function(e){
            e.preventDefault();
            localStorage.clear();
            urlInput.value = "";
            sampleInput.value = "";
            document.getElementById("singleFormOutput").innerHTML = "";
            document.getElementById("multiFormOutput").innerHTML = "";
        });

        function updateUiSingle(sampleNum, outputUrl){
            const output = document.getElementById("singleFormOutput");
            const link = createDocumentLink(outputUrl);
            output.innerText = `The URL for sample ${sampleNum} is: `;
            output.appendChild(link);
            output.className = "mt-3";
        }

        function updateUiMulti(rangeStart, rangeEnd, outputUrl){
            const output = document.getElementById("multiFormOutput");
            const link = createDocumentLink(outputUrl);
            output.innerText = `The URL for samples ${rangeStart}-${rangeEnd} is: `;
            output.appendChild(link);
            output.className = "mt-3";
        }

        function createDocumentLink(outputUrl){
            const link = document.createElement('a');
            link.href = outputUrl;
            link.textContent = outputUrl;
            link.target = '_blank';
            link.className = "p-3 output-link";
            return link;
        }

        function showErrorMsg(){
            document.getElementById("errorMsg").classList.remove("invisible");
        }

        function checkHideError(){
            const errorMsg = document.getElementById("errorMsg");
            if (!errorMsg.classList.contains("invisible")) {
                errorMsg.className = "invisible";
            }
        }

        function saveToLocal(url, sample){
            localStorage.setItem('url', url);
            localStorage.setItem('sampleNum', sample);
        }
    </script>
</body>
</html>
"""

def parse_url(url, sample_num):
    """Parse the input URL and extract parameters."""
    try:
        if BASE_URL not in url:
            return None, None
        
        params_string = url.split(BASE_URL)[1]
        params = params_string.split('&')
        
        static_params = {}
        inst_id = None
        
        for param in params:
            if '=' in param:
                key, value = param.split('=', 1)
                value = value.split('#')[0]
                
                if key != 'instid':
                    static_params[key] = value
                else:
                    inst_id = int(value)
        
        if inst_id is None:
            return None, None
        
        difference = inst_id - int(sample_num)
        return static_params, difference
    
    except Exception as e:
        print(f"Error parsing URL: {e}")
        return None, None

def construct_single_url(sample_num, difference, static_params):
    """Construct a single sample URL."""
    partid = static_params.get('partid', '')
    jobid = static_params.get('jobid', '')
    lotid = static_params.get('lotid', '')
    
    new_inst_id = int(sample_num) + int(difference)
    
    new_url = (f"{BASE_URL}partid={partid}&instid={new_inst_id}"
               f"&jobid={jobid}&lotid={lotid}")
    
    return new_url

def construct_multi_url(range_start, range_end, difference, static_params):
    """Construct a multi-sample URL."""
    partid = static_params.get('partid', '')
    jobid = static_params.get('jobid', '')
    lotid = static_params.get('lotid', '')
    
    new_inst_id = int(range_start) + int(difference)
    new_inst_id_last = int(range_end) + int(difference)
    sample_ids = f"{new_inst_id}-{new_inst_id_last}"
    
    multi_lotid = lotid[:-1] if lotid else ''
    
    new_url = (f"{MULTI_BASE_URL}&partid={partid}&instid={new_inst_id}"
               f"&jobid={jobid}&sampleids={sample_ids}&lotid={multi_lotid}")
    
    return new_url

@app.route('/')
def index():
    """Render the main page."""
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate_single', methods=['POST'])
def generate_single():
    """Generate a single sample URL."""
    try:
        data = request.json
        base_url = data.get('base_url', '').strip()
        base_sample = data.get('base_sample')
        target_sample = data.get('target_sample')
        
        if not base_url or not base_sample or not target_sample:
            return jsonify({'error': 'Missing required fields'}), 400
        
        if int(target_sample) < 1:
            return jsonify({'error': 'Target sample must be greater than 0'}), 400
        
        static_params, difference = parse_url(base_url, base_sample)
        
        if static_params is None:
            return jsonify({'error': 'Invalid URL format'}), 400
        
        output_url = construct_single_url(target_sample, difference, static_params)
        
        return jsonify({
            'success': True,
            'url': output_url,
            'sample': target_sample
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate_multi', methods=['POST'])
def generate_multi():
    """Generate a multi-sample URL."""
    try:
        data = request.json
        base_url = data.get('base_url', '').strip()
        base_sample = data.get('base_sample')
        range_start = data.get('range_start')
        range_end = data.get('range_end')
        
        if not base_url or not base_sample or not range_start or not range_end:
            return jsonify({'error': 'Missing required fields'}), 400
        
        if int(range_end) <= int(range_start):
            return jsonify({'error': 'End sample must be greater than start sample'}), 400
        
        static_params, difference = parse_url(base_url, base_sample)
        
        if static_params is None:
            return jsonify({'error': 'Invalid URL format'}), 400
        
        output_url = construct_multi_url(range_start, range_end, difference, static_params)
        
        return jsonify({
            'success': True,
            'url': output_url,
            'range_start': range_start,
            'range_end': range_end
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def run_app():
    """Run the Flask app."""
    app.run(debug=False, port=5000, use_reloader=False)

# Check if Flask is installed
try:
    from flask import Flask
    flask_installed = True
except ImportError:
    flask_installed = False
    print("Flask is not installed. Installing now...")
    import subprocess
    subprocess.check_call(['pip', 'install', 'flask'])
    print("Flask installed successfully!")

# Start Flask in a background thread
print("Starting Flask server...")
thread = Thread(target=run_app)
thread.daemon = True
thread.start()

# Wait a moment for the server to start
time.sleep(2)

print("\n" + "="*60)
print("HighQA URL Generator is now running!")
print("="*60)
print("\nOpen your browser and go to: http://localhost:5000")
print("\nTo display in this notebook, run in a new cell:")
print("  from IPython.display import IFrame")
print("  IFrame(src='http://localhost:5000', width=1000, height=800)")
print("\nTo stop the server: Restart the kernel")
print("="*60)
