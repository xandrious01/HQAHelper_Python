# HighQA URL Generator - Flask Application

This is a Flask conversion of the JavaScript-based HighQA URL Generator web application. It allows you to generate HighQA URLs for faster navigation through sample checks.

## Project Structure

```
highqa-url-generator/
│
├── app.py                      # Main Flask application
├── run_flask_app.ipynb         # Jupyter notebook for running the app
├── requirements.txt            # Python dependencies
│
├── templates/
│   └── index.html             # HTML template
│
└── static/
    ├── script.js              # JavaScript for frontend
    └── style.css              # CSS styling
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. Install the required packages:

```bash
pip install flask
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

## Running the Application

### Method 1: Standard Python Script

Run the Flask app directly from the command line:

```bash
python app.py
```

Then open your browser and navigate to:
```
http://localhost:5000
```

### Method 2: From Jupyter Notebook (Recommended)

1. Open the `run_flask_app.ipynb` notebook in Jupyter
2. Run the cell that starts the Flask server with threading
3. The app will be available at `http://localhost:5000`
4. You can optionally display it in an iframe within the notebook

### Method 3: Google Colab

If you're using Google Colab:

1. Install ngrok:
```python
!pip install flask-ngrok pyngrok
```

2. Modify the app to use ngrok:
```python
from flask_ngrok import run_with_ngrok
run_with_ngrok(app)
app.run()
```

This will provide a public URL that you can access from anywhere.

## How to Use the Application

1. **Setup Base URL and Sample**:
   - Enter a complete HighQA URL for any sample check
   - Enter the sample number that corresponds to that URL
   - The app will remember these values using localStorage

2. **Generate Single Sample URL**:
   - Enter the desired sample number in the left form
   - Click "Make my URL"
   - The generated URL will appear below

3. **Generate Multi-Sample URL**:
   - Enter the first sample number in the range
   - Enter the last sample number in the range
   - Click "Make my URL"
   - The generated URL for the range will appear below

4. **Clear All**:
   - Click the "Clear All" button to reset all inputs and clear saved values

## Key Features

- **Backend URL Generation**: All URL parsing and construction is now handled by Python on the server
- **LocalStorage**: Remembers your base URL and sample number between sessions
- **Input Validation**: Validates inputs before generating URLs
- **Error Handling**: Provides clear error messages for invalid inputs
- **Responsive Design**: Works on desktop and mobile devices

## Technical Details

### Flask Routes

- `GET /` - Serves the main HTML page
- `POST /generate_single` - Generates a single sample URL
- `POST /generate_multi` - Generates a multi-sample URL range

### Python Functions

- `parse_url(url, sample_num)` - Parses input URL and extracts parameters
- `construct_single_url(sample_num, difference, static_params)` - Builds single sample URL
- `construct_multi_url(range_start, range_end, difference, static_params)` - Builds multi-sample URL

### API Endpoints

#### Generate Single URL
**POST** `/generate_single`

Request body:
```json
{
  "base_url": "https://highqaim:4085/dims/?partid=27286&instid=1465135&jobid=33769&lotid=-1#",
  "base_sample": 1,
  "target_sample": 5
}
```

Response:
```json
{
  "success": true,
  "url": "https://highqaim:4085/dims/?partid=27286&instid=1465139&jobid=33769&lotid=-1",
  "sample": 5
}
```

#### Generate Multi URL
**POST** `/generate_multi`

Request body:
```json
{
  "base_url": "https://highqaim:4085/dims/?partid=27286&instid=1465135&jobid=33769&lotid=-1#",
  "base_sample": 1,
  "range_start": 3,
  "range_end": 10
}
```

Response:
```json
{
  "success": true,
  "url": "https://highqaim:4085/dimsmulti/?&partid=27286&instid=1465137&jobid=33769&sampleids=1465137-1465144&lotid=-",
  "range_start": 3,
  "range_end": 10
}
```

## Troubleshooting

### Port Already in Use

If you get an error that port 5000 is already in use, you can change the port in `app.py`:

```python
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Change to any available port
```

### Flask Not Found

If you get a "Flask not found" error, make sure you've installed Flask:

```bash
pip install flask
```

### Templates Not Found

Make sure your directory structure is correct:
- `templates/` folder should contain `index.html`
- `static/` folder should contain `script.js` and `style.css`

### Running in Jupyter

If running in Jupyter, make sure to:
- Use `use_reloader=False` when calling `app.run()`
- Run Flask in a separate thread to avoid blocking the notebook
- Set `debug=False` to prevent reload issues

## Differences from Original JavaScript Version

1. **Backend Processing**: URL parsing and construction now happens on the server
2. **API-based**: Frontend communicates with backend via REST API
3. **Better Error Handling**: More robust error checking on both client and server
4. **Jupyter Compatible**: Can be run directly from Jupyter notebooks
5. **Testable**: Python functions can be tested independently

## Development

To run in development mode with auto-reload:

```bash
export FLASK_ENV=development
flask run
```

Or:

```python
app.run(debug=True)
```

## License

This is an internal tool for HighQA URL generation.

## Support

For issues or questions, please contact your system administrator.
