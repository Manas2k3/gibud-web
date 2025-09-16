import streamlit as st
import os
from dotenv import load_dotenv
import google.generativeai as genai
from PIL import Image
from streamlit_cropper import st_cropper
from datetime import datetime
import io

# Load API key from .env
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("❌ GEMINI_API_KEY not found in .env file")
    st.stop()

# Configure Gemini
genai.configure(api_key=api_key)

# Page config
st.set_page_config(
    page_title="Tongue Image Analysis", 
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for enhanced UI
st.markdown(
    """
    <style>
        /* Mobile-first responsive design */
        @media (max-width: 768px) {
            .main .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
            
            .report-section {
                padding: 15px !important;
                font-size: 14px !important;
            }
            
            h1 {
                font-size: 2rem !important;
            }
        }

        /* Main background gradient: red & white */
        .stApp {
            background: linear-gradient(120deg, #ffe6e6 0%, #ffffff 50%, #ffcccc 100%);
            color: #2c2c2c;
        }

        /* Headings */
        h1, h2, h3 {
            color: #800000;
        }

        /* File uploader label & uploaded image caption in black */
        .stFileUploader label, .stImage > div > img + div {
            color: #000000 !important;
        }

        /* Button style: red background with hover effect */
        div.stButton > button {
            background-color: #ff0000;
            color: #ffffff;
            font-weight: bold;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            transition: all 0.3s ease;
        }

        div.stButton > button:hover {
            background-color: #cc0000;
            transform: translateY(-2px);
        }

        /* Download button styling */
        .stDownloadButton > button {
            background-color: #28a745;
            color: white;
            border: none;
            border-radius: 8px;
            font-weight: bold;
        }

        .stDownloadButton > button:hover {
            background-color: #218838;
        }

        /* Report sections with enhanced styling */
        .report-section {
            background: linear-gradient(135deg, #fff0f0 70%, #ffd6d6 100%);
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            border: 1px solid #cc6666;
            box-shadow: 2px 2px 15px rgba(128, 0, 0, 0.15);
            color: #2c2c2c;
            font-size: 16px;
            line-height: 1.6;
            position: relative;
        }

        .report-section::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #ff0000, #cc0000);
            border-radius: 12px 12px 0 0;
        }

        /* Tooltip styling */
        .tooltip {
            display: inline-block;
            background-color: #800000;
            color: white;
            padding: 4px 8px;
            border-radius: 50%;
            font-size: 12px;
            margin-left: 8px;
            cursor: help;
            position: relative;
        }

        .tooltip:hover::after {
            content: attr(title);
            position: absolute;
            bottom: 125%;
            left: 50%;
            margin-left: -80px;
            width: 160px;
            background-color: #333;
            color: white;
            text-align: center;
            border-radius: 6px;
            padding: 8px;
            font-size: 12px;
            z-index: 1000;
            opacity: 1;
        }

        .tooltip:hover::before {
            content: "";
            position: absolute;
            top: -5px;
            left: 50%;
            margin-left: -5px;
            border-width: 5px;
            border-style: solid;
            border-color: #333 transparent transparent transparent;
            z-index: 1000;
        }

        /* Info box styling */
        .info-box {
            background-color: #e8f4f8;
            border-left: 4px solid #0066cc;
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
        }

        /* Success message styling */
        .success-message {
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            padding: 15px;
            border-radius: 8px;
            margin: 15px 0;
        }

        /* Progress indicator */
        .progress-container {
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            margin: 20px 0;
        }

        /* Footer with better styling */
        .footer {
            background: linear-gradient(90deg, #800000, #cc0000);
            color: white;
            text-align: center;
            padding: 15px;
            margin-top: 50px;
            border-radius: 10px;
            font-size: 14px;
            font-weight: bold;
        }

        /* Crop section styling */
        .crop-section {
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            margin: 15px 0;
            border: 1px dashed #800000;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Helper function for tooltips
def info_tooltip(text):
    return f'<span class="tooltip" title="{text}">ℹ</span>'

# Title with enhanced styling
st.markdown("""
    <div style="text-align: center; margin-bottom: 30px;">
        <h1>👅 Tongue Health Analysis</h1>
        <p style="color: #666; font-size: 18px;">AI-powered tongue health assessment tool</p>
    </div>
""", unsafe_allow_html=True)

# Info box with instructions
st.markdown("""
    <div class="info-box">
        <h4>📋 How to use this tool:</h4>
        <ol>
            <li>Upload a clear image of your tongue</li>
            <li>Optionally crop the image to focus on your tongue</li>
            <li>Click "Analyze" to get your health assessment</li>
            <li>Download your report for future reference</li>
        </ol>
        <p><strong>💡 Tip:</strong> For best results, take the photo in good lighting with your tongue fully extended.</p>
    </div>
""", unsafe_allow_html=True)

# File uploader with enhanced UI
uploaded_file = st.file_uploader(
    "📸 Upload a tongue image", 
    type=["jpg", "jpeg", "png"],
    help="Supported formats: JPG, JPEG, PNG. Max file size: 200MB"
)

if uploaded_file:
    image = Image.open(uploaded_file)
    
    # Display uploaded image with better styling
    st.markdown("### 🖼 Uploaded Image")
    st.image(image, caption=f"📁 {uploaded_file.name}", use_container_width=True)
    
    # Cropping section with enhanced UI
    st.markdown("""
        <div class="crop-section">
            <h3>✂ Crop Image (Optional)</h3>
            <p>Drag the corners of the red box to focus on your tongue for better analysis.</p>
        </div>
    """, unsafe_allow_html=True)
    
    cropped_img = st_cropper(
        image, 
        realtime_update=True, 
        box_color="#ff0000",
        aspect_ratio=None
    )

    # Analysis button with enhanced styling
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        analyze_button = st.button("🔍 Analyze Tongue Image", use_container_width=True)

    if analyze_button:
        # Progress indicator
        st.markdown("""
            <div class="progress-container">
                <h4>🔄 Analyzing your tongue image...</h4>
                <p>Please wait while our AI examines the image</p>
            </div>
        """, unsafe_allow_html=True)
        
        with st.spinner("Processing image with AI..."):
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")

                # Enhanced prompt for better analysis
                prompt = """
                You are an expert medical AI assistant analyzing a tongue image for health assessment.
                Provide a comprehensive analysis in plain, easy-to-understand language.
                
                Structure your response exactly as follows:

                1. Shape & Texture Analysis
                - Overall condition assessment
                - Confidence level (0-100%)
                - Detailed explanation in simple terms

                2. Color Analysis
                - Primary color observed
                - Color variation notes
                - Confidence level (0-100%)
                - Health implications in layman terms

                3. Overall Health Assessment
                - Summary of key findings
                - Potential health indicators
                - Recommended next steps
                - Important disclaimer about medical consultation

                Please be thorough but use simple language that anyone can understand.
                """

                response = model.generate_content([prompt, cropped_img]).text
                
                # Generate timestamp for report
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Success message
                st.markdown("""
                    <div class="success-message">
                        <h4>✅ Analysis Complete!</h4>
                        <p>Your tongue health assessment is ready. Review the results below.</p>
                    </div>
                """, unsafe_allow_html=True)

                # Parse and display results with enhanced UI
                sections = response.split('2.')
                
                # Shape & Texture Section
                st.markdown(f"""
                <h3>📊 Shape & Texture Analysis 
                <span class="tooltip" title="Analysis of tongue surface, edges, and overall structure">ℹ</span>
                </h3>
                """, unsafe_allow_html=True)
                shape_content = sections[0].replace('1.', '').strip()
                st.markdown(f"<div class='report-section'>{shape_content}</div>", unsafe_allow_html=True)

                # Color Analysis Section
                if len(sections) > 1:
                    color_sections = sections[1].split('3.')
                    st.markdown(f"""
                    <h3>🎨 Color Analysis 
                    <span class="tooltip" title="Examination of tongue color and pigmentation patterns">ℹ</span>
                    </h3>
                    """, unsafe_allow_html=True)
                    color_content = color_sections[0].strip()
                    st.markdown(f"<div class='report-section'>{color_content}</div>", unsafe_allow_html=True)

                    # Overall Health Assessment Section
                    if len(color_sections) > 1:
                        st.markdown(f"""
                        <h3>📋 Overall Health Assessment 
                        <span class="tooltip" title="Comprehensive summary and recommendations">ℹ</span>
                        </h3>
                        """, unsafe_allow_html=True)
                        final_content = color_sections[1].strip()
                        st.markdown(f"<div class='report-section'>{final_content}</div>", unsafe_allow_html=True)

                # Enhanced disclaimer
                st.markdown("""
                    <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; border-radius: 8px; margin: 20px 0;">
                        <h4 style="color: #856404;">⚠ Important Medical Disclaimer</h4>
                        <p style="color: #856404; margin: 0;">This AI analysis is for informational purposes only and should not replace professional medical advice, diagnosis, or treatment. Always consult with a qualified healthcare provider for medical concerns.</p>
                    </div>
                """, unsafe_allow_html=True)

                # Download report functionality
                st.markdown("### 📥 Download Your Report")
                
                # Create downloadable report
                report_content = f"""
TONGUE HEALTH ANALYSIS REPORT
Generated on: {timestamp}
Image: {uploaded_file.name}

{response}

DISCLAIMER:
This analysis is generated by AI and is for informational purposes only.
Always consult with a qualified healthcare provider for medical concerns.

Report generated by BabyCue Tongue Health Analysis Tool
                """
                
                # Download button
                st.download_button(
                    label="📄 Download Report (TXT)",
                    data=report_content,
                    file_name=f"tongue_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    help="Download your analysis report as a text file"
                )

            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                st.markdown("""
                    <div style="background-color: #f8d7da; border: 1px solid #f5c6cb; padding: 15px; border-radius: 8px;">
                        <h4 style="color: #721c24;">🔧 Troubleshooting Tips:</h4>
                        <ul style="color: #721c24;">
                            <li>Check your internet connection</li>
                            <li>Ensure the image is clear and well-lit</li>
                            <li>Try uploading a different image format</li>
                            <li>Refresh the page and try again</li>
                        </ul>
                    </div>
                """, unsafe_allow_html=True)

# Enhanced footer
st.markdown("""
    <div class="footer">
        <p>🔹 Powered by <strong>BabyCue</strong> 🔹</p>
        <p style="font-size: 12px; margin-top: 5px;">
            Advanced AI Technology • Secure • Reliable • User-Friendly
        </p>
    </div>
""", unsafe_allow_html=True)