#Important imports
import os
import shutil

from flask import request, render_template
from PIL import Image
import cv2
import imutils
from skimage.metrics import structural_similarity

from app import app


BASE_DIR = os.path.abspath(os.path.dirname(__file__))

#adding path to config
app.config['INITIAL_FILE_UPLOADS'] = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['EXISTING_FILE'] = os.path.join(BASE_DIR, 'static', 'original')
app.config['GENERATED_FILE'] = os.path.join(BASE_DIR, 'static', 'generated')

for directory in [app.config['INITIAL_FILE_UPLOADS'], app.config['EXISTING_FILE'], app.config['GENERATED_FILE']]:
    os.makedirs(directory, exist_ok=True)


def ensure_reference_image():
    reference_path = os.path.join(app.config['EXISTING_FILE'], 'image.jpg')
    if os.path.exists(reference_path):
        return reference_path

    sample_reference = os.path.abspath(os.path.join(BASE_DIR, '..', 'sample data', 'original.jpg'))
    if os.path.exists(sample_reference):
        shutil.copyfile(sample_reference, reference_path)
        return reference_path

    raise FileNotFoundError('Reference image not found')


#Route to home page
@app.route("/", methods=["GET", "POST"])
def index():
    #Execute if request is get
    if request.method == "GET":
        return render_template("index.html")

    #execute if request is post
    if request.method == "POST":
        file_upload = request.files.get('file_upload')
        if not file_upload or file_upload.filename == '':
            return render_template('index.html', pred='No file uploaded')

        uploaded_path = os.path.join(app.config['INITIAL_FILE_UPLOADS'], 'image.jpg')
        reference_path = ensure_reference_image()

        #Resize and save the uploaded image
        uploaded_image = Image.open(file_upload).convert('RGB').resize((250, 160))
        uploaded_image.save(uploaded_path)

        #Resize and save the original image to ensure both uploaded and original matches in size
        original_image = Image.open(reference_path).convert('RGB').resize((250, 160))
        original_image.save(reference_path)

        #Read uploaded and original image as array
        original_image = cv2.imread(reference_path)
        uploaded_image = cv2.imread(uploaded_path)

        if original_image is None or uploaded_image is None:
            return render_template('index.html', pred='Unable to process uploaded image')

        #Convert image into grayscale
        original_gray = cv2.cvtColor(original_image, cv2.COLOR_BGR2GRAY)
        uploaded_gray = cv2.cvtColor(uploaded_image, cv2.COLOR_BGR2GRAY)

        #calculate structural similarity
        (score, diff) = structural_similarity(original_gray, uploaded_gray, full=True)
        diff = (diff * 255).astype('uint8')

        #calculate threshold and contours
        thresh = cv2.threshold(diff, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
        cnts = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = imutils.grab_contours(cnts)

        #Draw contours on the image
        for c in cnts:
            (x, y, w, h) = cv2.boundingRect(c)
            cv2.rectangle(original_image, (x, y), (x + w, y + h), (0, 0, 255), 2)
            cv2.rectangle(uploaded_image, (x, y), (x + w, y + h), (0, 0, 255), 2)

        #save all outputs images(if required)
        cv2.imwrite(os.path.join(app.config['GENERATED_FILE'], 'image_original.jpg'), original_image)
        cv2.imwrite(os.path.join(app.config['GENERATED_FILE'], 'image_uploaded.jpg'), uploaded_image)
        cv2.imwrite(os.path.join(app.config['GENERATED_FILE'], 'image_diff.jpg'), diff)
        cv2.imwrite(os.path.join(app.config['GENERATED_FILE'], 'image_thresh.jpg'), thresh)
        return render_template('index.html', pred=str(round(score * 100, 2)) + '%' + 'correct')


#main function
if __name__ == '__main__':
    app.run(debug=True)
