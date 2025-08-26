import streamlit as st
import paramiko
import streamlit.components.v1 as components
import psutil
import pywhatkit
import smtplib
from email.mime.text import MIMEText
from googlesearch import search
import requests
from PIL import Image, ImageDraw
from twilio.rest import Client
import tempfile
import os
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer, KNNImputer
import boto3
import time
import urllib.parse
import pymongo
import json
# import aws_tools
# Make sure aws_tools.py exists in your project directory or install the required package.
# If you have your own aws_tools.py, place it in the same folder as this script.
# If it's a package, install it using: pip install aws_tools




# Streamlit config
st.set_page_config(page_title="🛠️ All-in-One Automation & SSH Manager", layout="wide")
st.title("Multi-Feature Automation, SSH, and Web Tools")

menu = st.sidebar.radio(
    "Choose Module",
    ["SSH Manager", "Linux", "Docker", "Web App", "Automation Tasks", "Machine Learning Tasks", "AWS Tools"]
)

# Helper functions for SSH
def ssh_connect(host, user, pwd):
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(host, username=user, password=pwd, timeout=10)
    return ssh

def run_ssh_command(command):
    ssh = st.session_state.get("ssh_client")
    if not ssh:
        st.warning("Please connect to SSH first!")
        return None, None
    stdin, stdout, stderr = ssh.exec_command(command)
    return stdout.read().decode(), stderr.read().decode()

# ================= SSH Manager =================
if menu == "SSH Manager":
    st.header("SSH Connection")
    with st.form("ssh_form", clear_on_submit=False):
        hostname = st.text_input("Server IP", placeholder="192.168.1.10")
        username = st.text_input("Username", "root")
        password = st.text_input("Password", type="password")
        connect_btn = st.form_submit_button("Connect")

    if connect_btn:
        try:
            ssh = ssh_connect(hostname, username, password)
            st.session_state.ssh_client = ssh
            st.success(f"Connected to {hostname} as {username}")
        except Exception as e:
            st.error(f"Connection failed: {e}")
            st.session_state.ssh_client = None

# ================= Linux Commands =================
elif menu == "Linux":
    st.header("Linux Commands")
    if "ssh_client" not in st.session_state:
        st.warning("Connect to SSH first in SSH Manager.")
    else:
        commands = [
            "whoami", "hostname", "uname -a", "date", "uptime", "pwd", "ls -l",
            "ls -la", "df -h", "free -m", "ps aux", "systemctl status",
            "journalctl -xe", "ifconfig", "ip addr", "ping -c 4 google.com",
            "echo Hello World", "Custom Command"
        ]
        selected = st.selectbox("Select Linux command", commands)
        if selected == "Custom Command":
            command = st.text_area("Enter command", "echo Hello World")
        else:
            command = selected

        if st.button("Run Command"):
            out, err = run_ssh_command(command)
            st.subheader("Output")
            st.code(out if out else "(No output)")
            if err:
                st.subheader("Error")
                st.code(err)

# ================= Docker Commands =================
elif menu == "Docker":
    st.header("Docker Commands")
    if "ssh_client" not in st.session_state:
        st.warning("Connect to SSH first in SSH Manager.")
    else:
        docker_cmds = [
            "docker --version", "docker ps", "docker ps -a", "docker images",
            "docker start", "docker stop", "docker restart", "docker rm",
            "docker exec", "docker run", "docker logs", "docker build",
            "docker pull", "docker rmi", "docker info", "Custom command"
        ]
        selected = st.selectbox("Pick Docker command", docker_cmds)
        if selected == "Custom command":
            command = st.text_input("Enter Docker command")
        elif selected == "docker exec":
            cid = st.text_input("Container ID")
            cmd = st.text_input("Command inside container", "/bin/bash")
            command = f"docker exec -it {cid} {cmd}"
        elif selected == "docker run":
            image = st.text_input("Image name (with tag)")
            options = st.text_input("Options", "-it --rm")
            inside_cmd = st.text_input("Command inside container", "/bin/bash")
            command = f"docker run {options} {image} {inside_cmd}"
        else:
            arg = st.text_input("Argument (if applicable)")
            command = f"{selected} {arg}" if arg else selected

        if st.button("Run Docker Command"):
            out, err = run_ssh_command(command)
            st.subheader("Output")
            st.code(out if out else "(No output)")
            if err:
                st.subheader("Error")
                st.code(err)

# ================= Web App Tools =================

elif menu == "Web App":
    st.title("Web App Tools")
    st.info("This is your pure HTML/JS Web App running inside Streamlit.")

    html_code = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Full Web Tools Demo</title>
  <style>
    body {
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background: #121212;
      color: #f0f0f0;
      padding: 20px;
    }
    h2 {
      background: rgba(255, 255, 255, 0.08);
      padding: 12px 18px;
      border-radius: 10px;
      margin-top: 30px;
      border-left: 6px solid #00bcd4;
    }
    button, a {
      background: linear-gradient(135deg, #00bcd4, #2196f3);
      color: #fff;
      padding: 10px 20px;
      text-decoration: none;
      margin: 8px 4px;
      border: none;
      border-radius: 6px;
      cursor: pointer;
      display: inline-block;
      transition: background 0.3s ease;
    }
    button:hover, a:hover {
      background: linear-gradient(135deg, #2196f3, #00bcd4);
    }
    video, canvas {
      border: 3px solid #00bcd4;
      border-radius: 8px;
      margin: 10px 0;
    }
    #map {
      height: 400px;
      width: 100%;
      margin-top: 20px;
      border: 3px solid #00bcd4;
      border-radius: 8px;
    }
    #xml {
      background: rgba(255, 255, 255, 0.08);
      padding: 14px;
      margin: 10px 0;
      border-radius: 8px;
      font-family: 'Courier New', Courier, monospace;
      color: #00e676;
      white-space: pre-wrap;
    }
  </style>
</head>
<body>

  <h2>📸 Take Picture</h2>
  <video id="video" width="320" height="240" autoplay></video><br>
  <button onclick="takePicture()">Take Picture</button>
  <canvas id="canvas" width="320" height="240"></canvas><br>
  <a id="downloadImage" download="photo.png">Download Picture</a>

  <h2>🎥 Record Video</h2>
  <video id="preview" width="320" height="240" autoplay></video><br>
  <button onclick="startRecording()">Start Recording</button>
  <button onclick="stopRecording()">Stop & Download</button>

  <h2>📍 Live Location</h2>
  <p id="location">Location will appear here...</p>
  <button onclick="getLocation()">Get Live Location</button>

  <h2>📄 Live Location XML</h2>
  <pre id="xml">&lt;location&gt;&lt;/location&gt;</pre>

  <h2>🗺️ Nearby Grocery Stores</h2>
  <div id="map"></div>

  <h2>📧 Send Email with Captured Image</h2>
  <a id="sendEmail" href="#" target="_blank">Send Email</a>

  <h2>📢 Post to Social Media</h2>
  <button onclick="postToSocial()">Post to Twitter & Facebook</button>

  <h2>💬 Send WhatsApp Message</h2>
  <a href="https://wa.me/919876543210?text=Hello%20from%20my%20web%20app!" target="_blank">Send WhatsApp Message</a>

  <h2>📱 Send Text Message (SMS)</h2>
  <a href="sms:+919876543210?body=Hello%20this%20is%20my%20web%20app%20SMS!" target="_blank">Send SMS</a>

  <script>
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const downloadImage = document.getElementById('downloadImage');
    const sendEmail = document.getElementById('sendEmail');

    navigator.mediaDevices.getUserMedia({ video: true }).then(stream => {
      video.srcObject = stream;
    });

    function takePicture() {
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const image = canvas.toDataURL('image/png');
      downloadImage.href = image;
      sendEmail.href = `mailto:someone@example.com?subject=My Photo&body=Here is my captured image.&attachment=${encodeURIComponent(image)}`;
    }

    const preview = document.getElementById('preview');
    let recordStream, recorder, chunks = [];

    navigator.mediaDevices.getUserMedia({ video: true, audio: true }).then(s => {
      preview.srcObject = s;
      recordStream = s;
    });

    function startRecording() {
      chunks = [];
      recorder = new MediaRecorder(recordStream);
      recorder.ondataavailable = e => chunks.push(e.data);
      recorder.onstop = () => {
        const blob = new Blob(chunks, { type: "video/webm" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "recorded_video.webm";
        a.click();
      };
      recorder.start();
      alert("Recording started...");
    }

    function stopRecording() {
      recorder.stop();
    }

    function getLocation() {
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(pos => {
          const lat = pos.coords.latitude;
          const lon = pos.coords.longitude;
          document.getElementById('location').innerHTML = `Latitude: ${lat}<br>Longitude: ${lon}`;
          document.getElementById('xml').textContent = `<location>\n  <latitude>${lat}</latitude>\n  <longitude>${lon}</longitude>\n</location>`;
          initMap(lat, lon);
        });
      } else {
        alert("Geolocation not supported");
      }
    }

    function postToSocial() {
      const text = encodeURIComponent("Hello! Sharing from my web app 🚀");
      window.open(`https://twitter.com/intent/tweet?text=${text}`, "_blank");
      window.open(`https://www.facebook.com/sharer/sharer.php?u=https://example.com&quote=${text}`, "_blank");
      alert("✅ Posts opened.");
    }

    function initMap(lat, lon) {
      const userLocation = { lat: lat, lng: lon };
      const map = new google.maps.Map(document.getElementById("map"), {
        center: userLocation,
        zoom: 15,
      });

      new google.maps.Marker({
        position: userLocation,
        map,
        title: "You are here",
        icon: "http://maps.google.com/mapfiles/ms/icons/blue-dot.png",
      });

      const service = new google.maps.places.PlacesService(map);
      service.nearbySearch(
        {
          location: userLocation,
          radius: 1000,
          type: ["grocery_or_supermarket"],
        },
        (results, status) => {
          if (status === google.maps.places.PlacesServiceStatus.OK) {
            results.forEach((place) => {
              new google.maps.Marker({
                position: place.geometry.location,
                map,
                title: place.name,
              });
            });
          }
        }
      );
    }
  </script>

  <script async defer src="https://maps.googleapis.com/maps/api/js?key=YOUR_API_KEY&libraries=places"></script>
</body>
</html>
"""
    components.html(html_code, height=1600, scrolling=True)

# ================= Machine Learning Tasks =================
elif menu == "Machine Learning Tasks":
    st.header("🤖 Machine Learning Tasks")

    ml_tasks = {
        "1. Data Imputation Techniques": """
Data imputation techniques to handle missing data:
- Simple imputation (mean/median/mode)
- KNN imputation
- Multiple imputation (MICE)
- Regression imputation
- Deep learning methods like Autoencoders
""",
        "2. Effect of Dropping Category": """
Dropping categories in categorical variables:
- The model learns a separate embedding for the dropped (unknown) category
- Dropped category weight influences predictions for unknown/missing data
- Can lead to reduced model accuracy if important categories are dropped
""",
        "3. Initializers and Their Use Cases": """
Common weight initializers:
- Xavier/Glorot: Suitable for sigmoid/tanh
- He: For ReLU activations, helps with deeper networks
- Random Uniform/Normal: Basic but can cause instability
- Lecun: For SELU activations

*Use proper initializer based on your activation choice.*
""",
        "4. Explore and Build LLM": """
Example: Load small LLM with HuggingFace transformers

- LLMs use stacked Transformer blocks with many layers, neurons, and attention heads
- Activations like GELU are common
- Building from scratch needs massive computational resources; fine-tuning a small model is recommended
""",
        "5. Optimizers Use Cases": """
Optimizers in machine learning:
- SGD: Simple, works well in many cases
- Adam: Adaptive, widely used in DL
- RMSProp: For recurrent networks
- AdaGrad: Good for sparse data
- Nadam, AdaDelta: Advanced variants

Choose optimizer based on data and model characteristics.
""",
        "6. Activation Functions and Pooling": """
Best activation-pooling pairs:
- ReLU + Max Pooling: Retains important features
- Sigmoid/Tanh + Average Pooling: Smooth feature aggregation
- SELU + AlphaDropout: For self-normalizing networks
"""
    }

    selected = st.selectbox("Choose Task", list(ml_tasks.keys()))
    st.markdown(f"### {selected}")
    st.write(ml_tasks[selected])

    if selected in ["3. Initializers and Their Use Cases", "5. Optimizers Use Cases"]:
        st.markdown("### Write your blog here:")
        blog_text = st.text_area("Blog Content", height=200)
        if st.button("Save Blog"):
            st.success("Blog content saved (functionality to be implemented)")

    if selected == "4. Explore and Build LLM":
        st.markdown("### Sample code to load a small LLM using HuggingFace transformers:")
        st.code("""
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "gpt2"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

input_text = "Explain artificial intelligence."
inputs = tokenizer(input_text, return_tensors="pt")
outputs = model.generate(**inputs, max_length=50)
print(tokenizer.decode(outputs[0]))
        """, language="python")
        st.info("Run this code locally with suitable resources.")

    if selected == "1. Data Imputation Techniques":
        st.markdown("### Run Example: Data Imputation with scikit-learn")

        example_data = np.array([[7, 2, np.nan], [4, np.nan, 6], [10, 5, 9]])
        st.write("Example data with missing values:")
        st.write(pd.DataFrame(example_data))

        imputer_type = st.selectbox("Imputation Technique", ["Mean", "Median", "Most Frequent", "KNN"])
        if st.button("Run Imputation"):
            if imputer_type == "KNN":
                imputer = KNNImputer(n_neighbors=2)
            else:
                strategies = {"Mean": "mean", "Median": "median", "Most Frequent": "most_frequent"}
                imputer = SimpleImputer(strategy=strategies[imputer_type])
            imputed_data = imputer.fit_transform(example_data)
            st.write(f"Imputed data using {imputer_type} strategy:")
            st.write(pd.DataFrame(imputed_data))

# ================= AWS Tasks =================
elif menu == "AWS Tools":
    st.header("AWS Tools")

    import aws_tools  # import your module

    action = st.selectbox("Choose AWS Task", [
        "Launch EC2 Instance",
        "Terminate EC2 Instance",
        "Query CloudWatch Logs",
        "Generate S3 Presigned URL"
    ])

    if action == "Launch EC2 Instance":
        if st.button("Launch"):
            instance_id = aws_tools.launch_instance()
            st.success(f"Launched instance {instance_id}")
            st.session_state["last_instance_id"] = instance_id

    elif action == "Terminate EC2 Instance":
        inst_id = st.text_input("Instance ID to Terminate", st.session_state.get("last_instance_id", ""))
        if st.button("Terminate") and inst_id:
            aws_tools.terminate_instance(inst_id)
            st.success(f"Terminated instance {inst_id}")

    elif action == "Query CloudWatch Logs":
        log_group = st.text_input("Log Group Name", "/aws/lambda/your-log-group")
        query = st.text_area("Query String", "fields @timestamp, @message | sort @timestamp desc | limit 20")
        if st.button("Run Query"):
            now = time.time()
            results = aws_tools.query_logs(log_group, query, now - 3600, now)
            st.write(results)

    elif action == "Generate S3 Presigned URL":
        bucket = st.text_input("S3 Bucket Name")
        object_key = st.text_input("Object Key (file name)")
        if st.button("Generate URL") and bucket and object_key:
            url = aws_tools.generate_presigned_url(bucket, object_key)
            st.text_area("Presigned URL", url, height=100)

# ================= Automation Tasks =================
elif menu == "Automation Tasks":
    st.header("Automation Tasks")

    task = st.selectbox(
        "Select Task",
        [
            "Read RAM Usage",
            "Send WhatsApp (pywhatkit)",
            "Send Email (SMTP)",
            "Send WhatsApp via Twilio",
            "Send SMS via Twilio",
            "Google Search",
            "Download Website",
            "Create Digital Image",
            "Face Swap (Placeholder)",
            "LLM Test (Placeholder)",
        ],
    )
    # Your existing Automation Task implementations here.
    # Due to length, you can reuse your current automation task code.

