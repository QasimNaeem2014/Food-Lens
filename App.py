import streamlit as st
import os
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO
from google import genai
from google.genai import types
import plotly.graph_objects as go
import json

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="Food Lens",
    page_icon="🍽",
    layout="wide",
)

# Enhanced CSS with modern design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

    * {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
        color: #ffffff;
    }

    /* Animated gradient background */
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Floating animation */
    @keyframes float {
        0% { transform: translateY(0px) rotate(0deg); }
        25% { transform: translateY(-15px) rotate(1deg); }
        50% { transform: translateY(-25px) rotate(0deg); }
        75% { transform: translateY(-15px) rotate(-1deg); }
        100% { transform: translateY(0px) rotate(0deg); }
    }

    @keyframes glow {
        0%, 100% { 
            filter: drop-shadow(0 0 20px rgba(0, 255, 136, 0.6))
                    drop-shadow(0 0 40px rgba(0, 212, 255, 0.4)); 
        }
        50% { 
            filter: drop-shadow(0 0 30px rgba(0, 255, 136, 0.8))
                    drop-shadow(0 0 60px rgba(0, 212, 255, 0.6)); 
        }
    }

    .main-title {
        text-align: center;
        font-size: 4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00ff88, #00d4ff, #7b2ff7);
        background-size: 200% 200%;
        animation: gradientShift 5s ease infinite, float 6s ease-in-out infinite, glow 3s ease-in-out infinite;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        text-shadow: 0 0 40px rgba(0, 255, 136, 0.3);
        display: inline-block;
        width: 100%;
    }

    .subtitle {
        text-align: center;
        font-size: 1.2rem;
        color: #b0b0b0;
        font-weight: 300;
        margin-bottom: 3rem;
        letter-spacing: 2px;
    }

    .welcome-section {
        background: rgba(26, 26, 46, 0.6);
        backdrop-filter: blur(10px);
        border-radius: 25px;
        padding: 2.5rem;
        margin: 2rem auto;
        max-width: 900px;
        border: 2px solid rgba(0, 255, 136, 0.2);
        box-shadow: 0 8px 32px rgba(0, 255, 136, 0.1);
    }

    .welcome-section h3 {
        color: #00ff88;
        font-size: 2rem;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: 700;
    }

    .welcome-section p {
        color: #d0d0d0;
        text-align: center;
        line-height: 1.8;
        font-size: 1.1rem;
    }

    .upload-container {
        background: rgba(26, 26, 46, 0.8);
        backdrop-filter: blur(15px);
        border-radius: 25px;
        padding: 3rem;
        margin: 2rem auto;
        border: 2px solid rgba(0, 255, 136, 0.3);
        box-shadow: 0 10px 40px rgba(0, 212, 255, 0.2);
        transition: all 0.3s ease;
    }

    .upload-container:hover {
        border-color: #00ff88;
        box-shadow: 0 15px 60px rgba(0, 255, 136, 0.3);
        transform: translateY(-5px);
    }

    .image-preview {
        border-radius: 20px;
        border: 3px solid #00ff88;
        box-shadow: 0 10px 40px rgba(0, 255, 136, 0.3);
        margin: 2rem auto;
        max-width: 600px;
        overflow: hidden;
    }

    .image-preview img {
        width: 100%;
        display: block;
    }

    .analyze-btn-container {
        text-align: center;
        margin: 2rem 0;
    }

    .stButton > button {
        background: linear-gradient(135deg, #00ff88, #00d4ff);
        color: #000000;
        font-weight: 700;
        padding: 1rem 3rem;
        border-radius: 15px;
        border: none;
        font-size: 1.2rem;
        letter-spacing: 1px;
        box-shadow: 0 5px 20px rgba(0, 255, 136, 0.4);
        transition: all 0.3s ease;
        text-transform: uppercase;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #00d4ff, #00ff88);
        box-shadow: 0 8px 30px rgba(0, 255, 136, 0.6);
        transform: translateY(-2px);
    }

    .stButton > button:active {
        transform: translateY(0px);
    }

    /* Results section styling */
    .results-container {
        background: rgba(26, 26, 46, 0.8);
        backdrop-filter: blur(15px);
        border-radius: 25px;
        padding: 2.5rem;
        margin: 2rem auto;
        border: 2px solid rgba(0, 212, 255, 0.3);
        box-shadow: 0 10px 40px rgba(0, 212, 255, 0.2);
    }

    .metric-card {
        background: rgba(15, 15, 30, 0.8);
        border-radius: 15px;
        padding: 1.5rem;
        text-align: center;
        border: 1px solid rgba(0, 255, 136, 0.2);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        border-color: #00ff88;
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0, 255, 136, 0.2);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #00ff88;
        margin: 0.5rem 0;
    }

    .metric-label {
        font-size: 1rem;
        color: #b0b0b0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Radio button styling */
    .stRadio > label {
        color: #00ff88;
        font-weight: 600;
        font-size: 1.1rem;
    }

    /* File uploader styling */
    .uploadedFile {
        border-color: #00ff88 !important;
    }

    @media (max-width: 768px) {
        .main-title {
            font-size: 2.5rem;
        }
        .upload-container {
            padding: 1.5rem;
        }
    }

    /* Pulsing animation for analyze button */
    @keyframes pulse {
        0% { box-shadow: 0 5px 20px rgba(0, 255, 136, 0.4); }
        50% { box-shadow: 0 5px 30px rgba(0, 255, 136, 0.7); }
        100% { box-shadow: 0 5px 20px rgba(0, 255, 136, 0.4); }
    }

    .stButton > button {
        animation: pulse 2s infinite;
    }
</style>
""", unsafe_allow_html=True)

# Session state
if "analyzed" not in st.session_state:
    st.session_state.analyzed = False
if "nutrition_data" not in st.session_state:
    st.session_state.nutrition_data = None
if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None
if "history" not in st.session_state:
    st.session_state.history = []
if "show_history" not in st.session_state:
    st.session_state.show_history = False

# API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# AI ANALYSIS FUNCTION (defined before use)
def analyze_food_with_gemini(image_bytes, api_key):
    try:
        client = genai.Client(api_key=api_key)
        model_name = "gemini-2.0-flash"

        prompt = """
        First check if this image contains food. If not, return:
        {
            "is_food": false,
            "message": "This doesn't appear to be a food item. Please upload an image of food or beverages for analysis."
        }

        If it IS food, return JSON:
        {
            "is_food": true,
            "food_name": "",
            "nutrition": {
                "calories": number,
                "protein": number,
                "carbohydrates": number,
                "fats": number,
                "fiber": number,
                "calcium": number,
                "iron": number,
                "vitamin_a": number,
                "vitamin_c": number,
                "vitamin_d": number
            },
            "serving_size": "",
            "health_score": number,
            "health_benefits": [],
            "concerns": [],
            "recommendation": ""
        }
        """

        contents = [
            types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=image_bytes)),
            types.Part(text=prompt)
        ]

        response_text = ""
        for chunk in client.models.generate_content_stream(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(response_modalities=["TEXT"])
        ):
            if chunk.candidates and chunk.candidates[0].content.parts:
                for part in chunk.candidates[0].content.parts:
                    if hasattr(part, "text"):
                        response_text += part.text

        json_start = response_text.find("{")
        json_end = response_text.rfind("}") + 1

        data = json.loads(response_text[json_start:json_end])

        return data

    except Exception as e:
        st.error(f"Error: {e}")
        return None


# HEADER
st.markdown('<h1 class="main-title">🍽 FOOD LENS</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AI-Powered Nutrition Analysis</p>', unsafe_allow_html=True)

# History toggle button
col1, col2, col3 = st.columns([1, 2, 1])
with col3:
    if st.button("📜 History" if not st.session_state.show_history else "🏠 Home", use_container_width=True):
        st.session_state.show_history = not st.session_state.show_history
        st.rerun()

# INTRO SECTION
st.markdown("""
<div class="welcome-section">
    <h3>✨ Welcome to Food Lens!</h3>
    <p style="font-family: 'Harrington', cursive;">Simply upload a photo of your meal, and our AI will instantly analyze its nutritional value. Get detailed insights into calories, health benefits, and macros to help you make smarter food choices every day.</p>
</div>
""", unsafe_allow_html=True)

# UPLOAD SECTION
col1, col2, col3 = st.columns([1, 3, 1])

with col2:
    upload_option = st.radio("📸 Choose Input Method:", ["Upload Image", "Take Photo"])

    uploaded_file = (
        st.file_uploader("", type=["jpg", "jpeg", "png"])
        if upload_option == "Upload Image"
        else st.camera_input("Take a picture of your food")
    )

# IMAGE PREVIEW
if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.session_state.uploaded_image = uploaded_file.getvalue()

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="image-preview">', unsafe_allow_html=True)
        st.image(image, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ANALYZE BUTTON
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🔍 ANALYZE NUTRITION", use_container_width=True):
            with st.spinner("🤖 AI is analyzing your food..."):
                result = analyze_food_with_gemini(st.session_state.uploaded_image, GEMINI_API_KEY)

                if result:
                    if not result.get("is_food", True):
                        st.error(result.get("message", "Not a food item"))
                    else:
                        st.session_state.nutrition_data = result
                        st.session_state.analyzed = True
                        # Add to history with timestamp
                        from datetime import datetime

                        history_entry = {
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "data": result,
                            "image": st.session_state.uploaded_image
                        }
                        st.session_state.history.insert(0, history_entry)  # Add to beginning
                        st.success("✅ Analysis complete!")
                        st.rerun()

# SHOW HISTORY OR MAIN APP
if st.session_state.show_history:
    st.markdown("---")
    st.markdown(
        "<h2 style='text-align: center; color: #00ff88; font-size: 2.5rem; margin: 2rem 0;'>📜 Analysis History</h2>",
        unsafe_allow_html=True)

    if not st.session_state.history:
        st.markdown("""
        <div style='text-align: center; padding: 3rem; background: rgba(26, 26, 46, 0.6); border-radius: 20px; margin: 2rem 0;'>
            <p style='color: #b0b0b0; font-size: 1.2rem;'>No history yet. Analyze some food to see your history!</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Clear history button
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state.history = []
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)

        # Display history items
        for idx, entry in enumerate(st.session_state.history):
            with st.expander(f"🍽️ {entry['data'].get('food_name', 'Food')} - {entry['timestamp']}",
                             expanded=(idx == 0)):
                col1, col2 = st.columns([1, 2])

                with col1:
                    st.image(entry['image'], caption="Food Image", use_container_width=True)

                with col2:
                    st.markdown(f"**Calories:** {entry['data']['nutrition']['calories']} kcal")
                    st.markdown(
                        f"**Protein:** {entry['data']['nutrition']['protein']}g | **Carbs:** {entry['data']['nutrition']['carbohydrates']}g | **Fats:** {entry['data']['nutrition']['fats']}g")
                    st.markdown(f"**Health Score:** {entry['data'].get('health_score', 0)}/100")
                    st.markdown(f"**Serving Size:** {entry['data'].get('serving_size', 'N/A')}")

                # View full analysis button
                if st.button(f"👁️ View Full Analysis", key=f"view_{idx}"):
                    st.session_state.nutrition_data = entry['data']
                    st.session_state.uploaded_image = entry['image']
                    st.session_state.analyzed = True
                    st.session_state.show_history = False
                    st.rerun()

    st.stop()  # Stop here if showing history

# DISPLAY RESULTS
if st.session_state.analyzed and st.session_state.nutrition_data:
    data = st.session_state.nutrition_data

    st.markdown("---")
    st.markdown(
        f"<h2 style='text-align: center; color: #00ff88; font-size: 2.5rem; margin: 2rem 0;'>📊 {data.get('food_name', 'Food')} Nutritional Breakdown</h2>",
        unsafe_allow_html=True)

    # Macronutrients Donut Chart
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("<h3 style='color: #00d4ff; text-align: center;'>🍴 Macronutrient Distribution</h3>",
                    unsafe_allow_html=True)

        # Create donut chart
        macros = [
            data["nutrition"]["protein"],
            data["nutrition"]["carbohydrates"],
            data["nutrition"]["fats"]
        ]
        labels = ['Protein', 'Carbs', 'Fats']
        colors = ['#00ff88', '#00d4ff', '#7b2ff7']

        fig_donut = go.Figure(data=[go.Pie(
            labels=labels,
            values=macros,
            hole=0.6,
            marker=dict(colors=colors, line=dict(color='#1a1a2e', width=3)),
            textinfo='label+percent',
            textfont=dict(size=16, color='white'),
            hovertemplate='<b>%{label}</b><br>%{value}g<br>%{percent}<extra></extra>'
        )])

        fig_donut.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': '#ffffff', 'size': 14},
            height=400,
            showlegend=False,
            annotations=[dict(
                text=f'{data["nutrition"]["calories"]}<br><span style="font-size:20px;">calories</span>',
                x=0.5, y=0.5,
                font_size=40,
                showarrow=False,
                font=dict(color='#00ff88')
            )]
        )

        st.plotly_chart(fig_donut, use_container_width=True)

    with col2:
        st.markdown("<h3 style='color: #00d4ff; text-align: center;'>⚡ Health Score</h3>", unsafe_allow_html=True)

        # Health Score Gauge
        health_score = data.get("health_score", 0)
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=health_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            number={'font': {'size': 60, 'color': '#00ff88'}},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 2, 'tickcolor': '#00ff88'},
                'bar': {'color': '#00ff88', 'thickness': 0.75},
                'bgcolor': 'rgba(26, 26, 46, 0.3)',
                'borderwidth': 3,
                'bordercolor': '#00ff88',
                'steps': [
                    {'range': [0, 33], 'color': 'rgba(255, 50, 50, 0.2)'},
                    {'range': [33, 66], 'color': 'rgba(255, 200, 0, 0.2)'},
                    {'range': [66, 100], 'color': 'rgba(0, 255, 136, 0.2)'}
                ],
                'threshold': {
                    'line': {'color': 'white', 'width': 4},
                    'thickness': 0.75,
                    'value': health_score
                }
            }
        ))

        fig_gauge.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': '#ffffff'},
            height=350,
            margin=dict(l=20, r=20, t=50, b=20)
        )

        st.plotly_chart(fig_gauge, use_container_width=True)

        # Score interpretation
        if health_score >= 75:
            score_text = "Excellent! 🌟"
            score_color = "#00ff88"
        elif health_score >= 50:
            score_text = "Good Choice 👍"
            score_color = "#ffd700"
        else:
            score_text = "Moderate ⚠"
            score_color = "#ff6b6b"

        st.markdown(
            f"<p style='text-align: center; font-size: 1.5rem; color: {score_color}; font-weight: 700;'>{score_text}</p>",
            unsafe_allow_html=True)

    # Vitamins & Minerals Bar Chart
    st.markdown("<br><h3 style='color: #00d4ff; text-align: center;'>💊 Vitamins & Minerals</h3>",
                unsafe_allow_html=True)

    vitamins = {
        'Fiber': data["nutrition"]["fiber"],
        'Calcium': data["nutrition"]["calcium"],
        'Iron': data["nutrition"]["iron"],
        'Vitamin A': data["nutrition"]["vitamin_a"],
        'Vitamin C': data["nutrition"]["vitamin_c"],
        'Vitamin D': data["nutrition"]["vitamin_d"]
    }

    fig_bar = go.Figure(data=[
        go.Bar(
            x=list(vitamins.keys()),
            y=list(vitamins.values()),
            marker=dict(
                color=list(vitamins.values()),
                colorscale=[[0, '#7b2ff7'], [0.5, '#00d4ff'], [1, '#00ff88']],
                line=dict(color='#1a1a2e', width=2)
            ),
            text=[f"{v}mg" if v > 0 else "trace" for v in vitamins.values()],
            textposition='outside',
            textfont=dict(size=14, color='white'),
            hovertemplate='<b>%{x}</b><br>%{y}mg<extra></extra>'
        )
    ])

    fig_bar.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': '#ffffff'},
        height=350,
        xaxis=dict(
            showgrid=False,
            color='#00ff88',
            tickfont=dict(size=14)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(255, 255, 255, 0.1)',
            color='#00ff88',
            title='Amount (mg)'
        ),
        margin=dict(l=50, r=50, t=30, b=50)
    )

    st.plotly_chart(fig_bar, use_container_width=True)

    # Macros Breakdown Table
    st.markdown("<br><h3 style='color: #00d4ff; text-align: center;'>📈 Detailed Breakdown</h3>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    macro_items = [
        ("💪 Protein", data["nutrition"]["protein"], "g", "#00ff88"),
        ("🍚 Carbohydrates", data["nutrition"]["carbohydrates"], "g", "#00d4ff"),
        ("🧈 Fats", data["nutrition"]["fats"], "g", "#7b2ff7"),
    ]

    for col, (label, value, unit, color) in zip([col1, col2, col3], macro_items):
        with col:
            st.markdown(f"""
            <div style='background: rgba(26, 26, 46, 0.6); border-radius: 15px; padding: 2rem; 
                        text-align: center; border: 2px solid {color}; box-shadow: 0 5px 20px {color}33;'>
                <p style='color: #b0b0b0; font-size: 1.1rem; margin-bottom: 0.5rem;'>{label}</p>
                <p style='color: {color}; font-size: 3rem; font-weight: 800; margin: 0;'>{value}</p>
                <p style='color: #b0b0b0; font-size: 1.2rem;'>{unit}</p>
            </div>
            """, unsafe_allow_html=True)

    # Benefits and Concerns in modern cards
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div style='background: rgba(0, 255, 136, 0.1); border-radius: 20px; padding: 2rem; 
                    border: 2px solid #00ff88; backdrop-filter: blur(10px);'>
            <h3 style='color: #00ff88; text-align: center; margin-bottom: 1.5rem;'>💚 Health Benefits</h3>
        """, unsafe_allow_html=True)

        for benefit in data.get("health_benefits", []):
            st.markdown(f"""
            <div style='background: rgba(0, 255, 136, 0.05); border-radius: 10px; padding: 1rem; 
                        margin-bottom: 0.8rem; border-left: 4px solid #00ff88;'>
                <p style='color: #ffffff; margin: 0; font-size: 1rem;'>✓ {benefit}</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style='background: rgba(255, 200, 0, 0.1); border-radius: 20px; padding: 2rem; 
                    border: 2px solid #ffc800; backdrop-filter: blur(10px);'>
            <h3 style='color: #ffc800; text-align: center; margin-bottom: 1.5rem;'>⚠ Concerns</h3>
        """, unsafe_allow_html=True)

        concerns = data.get("concerns", [])
        if concerns:
            for concern in concerns:
                st.markdown(f"""
                <div style='background: rgba(255, 200, 0, 0.05); border-radius: 10px; padding: 1rem; 
                            margin-bottom: 0.8rem; border-left: 4px solid #ffc800;'>
                    <p style='color: #ffffff; margin: 0; font-size: 1rem;'>• {concern}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("<p style='color: #b0b0b0; text-align: center;'>No major concerns identified!</p>",
                        unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # Recommendation Section
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style='background: rgba(123, 47, 247, 0.1); border-radius: 20px; padding: 2rem; 
                border: 2px solid #7b2ff7; backdrop-filter: blur(10px); text-align: center;'>
        <h3 style='color: #7b2ff7; margin-bottom: 1rem;'>💡 AI Recommendation</h3>
        <p style='color: #ffffff; font-size: 1.1rem; line-height: 1.8;'>{data.get("recommendation", "")}</p>
    </div>
    """, unsafe_allow_html=True)

    # Serving Size Info
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style='text-align: center; color: #b0b0b0; font-size: 1rem;'>
        <p>📏 Estimated Serving Size: <span style='color: #00ff88; font-weight: 600;'>{data.get("serving_size", "N/A")}</span></p>
    </div>
    """, unsafe_allow_html=True)

    # Reset button
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🔄 Analyze Another Meal", use_container_width=True):
            st.session_state.analyzed = False
            st.session_state.nutrition_data = None
            st.session_state.uploaded_image = None
            st.rerun()

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align: center; padding: 2rem; background: rgba(26, 26, 46, 0.6); border-radius: 20px; margin-top: 3rem;'>
    <p style='color: #b0b0b0; font-size: 0.9rem; margin-bottom: 0.5rem;'>⚠️ The Nutrition Data is AI Generated</p>
    <p style='color: #00ff88; font-size: 1.1rem; font-weight: 600; margin-bottom: 0.5rem;'>Developer: Muhammad Qasim Naeem ❤</p>
    <p style='color: #00d4ff; font-size: 1rem;'>📧 Contact me at <a href='mailto:14qasimnaeem.5239@gmail.com' style='color: #00d4ff; text-decoration: none;'>14qasimnaeem.5239@gmail.com</a></p>
    <p style='color: #7b2ff7; font-size: 0.95rem; margin-top: 0.5rem;'>✨ Made with love and AI</p>
</div>
""", unsafe_allow_html=True)