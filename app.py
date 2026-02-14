from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

# Constants
BASE_URL = "https://highqaim:4085/dims/?"
MULTI_BASE_URL = "https://highqaim:4085/dimsmulti/?"

def parse_url(url, sample_num):
    """
    Parse the input URL and extract parameters.
    Returns a tuple of (static_params dict, difference int)
    """
    try:
        # Split URL to get parameters
        if BASE_URL not in url:
            return None, None
        
        params_string = url.split(BASE_URL)[1]
        params = params_string.split('&')
        
        static_params = {}
        inst_id = None
        
        for param in params:
            if '=' in param:
                key, value = param.split('=', 1)
                # Remove any trailing # or other characters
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
    """
    Construct a single sample URL.
    """
    partid = static_params.get('partid', '')
    jobid = static_params.get('jobid', '')
    lotid = static_params.get('lotid', '')
    
    new_inst_id = int(sample_num) + int(difference)
    
    new_url = (f"{BASE_URL}partid={partid}&instid={new_inst_id}"
               f"&jobid={jobid}&lotid={lotid}")
    
    return new_url

def construct_multi_url(range_start, range_end, difference, static_params):
    """
    Construct a multi-sample URL.
    """
    partid = static_params.get('partid', '')
    jobid = static_params.get('jobid', '')
    lotid = static_params.get('lotid', '')
    
    new_inst_id = int(range_start) + int(difference)
    new_inst_id_last = int(range_end) + int(difference)
    sample_ids = f"{new_inst_id}-{new_inst_id_last}"
    
    # Remove the last character from lotid for multi URLs
    multi_lotid = lotid[:-1] if lotid else ''
    
    new_url = (f"{MULTI_BASE_URL}&partid={partid}&instid={new_inst_id}"
               f"&jobid={jobid}&sampleids={sample_ids}&lotid={multi_lotid}")
    
    return new_url

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')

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

if __name__ == '__main__':
    app.run(debug=True, port=5000)
