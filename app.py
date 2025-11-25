from flask import Flask, render_template, request, jsonify
from test_prediction_c import predict
from PIL import Image
import io
import os

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'  # Define a folder to store uploaded images
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Function to check allowed extensions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/information')
def information():
    return render_template('information.html')

@app.route('/playground', methods=['GET', 'POST'])
def playground():
    if request.method == 'POST':
        file = request.files.get('image')
        if file and allowed_file(file.filename):
            filename = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filename)
            print(f"File saved to {filename}")
            return jsonify({"message": "File uploaded successfully", "filename": file.filename})
        else:
            return jsonify({"message": "Invalid file format or no file uploaded"}), 400
    return render_template('playground.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/predict', methods=['GET', 'POST'])
def prediction():
    image_file = request.files['image']  # get image
    image = Image.open(io.BytesIO(image_file.read()))

    model_path = "best_model1.pth"
    classes = [str(i) for i in range(1, 8)]

    label = int(predict(image, model_path, classes))
    if 0 < label <= 2:
        stage = "Unripe"
    elif 2 < label <= 4:
        stage = "Ripe"
    elif 4 < label <= 6:
        stage = "Overripe"
    elif label >=7:
        stage = "Rot"
    days = 7 - label
    if stage == "Rot":days = "Rotten!"
    return jsonify({"stage": stage, "days_until_rot": days})

if __name__ == '__main__':
    app.run(debug=True, port=5000)