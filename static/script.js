const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const form = document.getElementById("uploadForm");
const button = document.getElementById("analyzeBtn");

// Show selected file name
fileInput.addEventListener("change", function () {

    if (this.files.length > 0) {
        fileName.innerHTML = "📄 Selected File: <b>" + this.files[0].name + "</b>";
    } else {
        fileName.innerHTML = "No file selected";
    }

});

// Change button while uploading
form.addEventListener("submit", function () {

    button.innerHTML = "⏳ Analyzing...";
    button.disabled = true;
    button.style.opacity = "0.7";

});