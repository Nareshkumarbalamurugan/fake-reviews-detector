import streamlit as st
import requests
import pandas as pd
try:
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

API_URL = "http://localhost:5000"

# Page config
st.set_page_config(
    page_title="Fake Review Detector",
    page_icon="🕵️‍♀️",
    layout="wide"
)

def get_model_metrics():
    """Fetch model metrics from API"""
    try:
        response = requests.get(f"{API_URL}/models")
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        st.error(f"Could not connect to API: {e}")
    return None

def predict_api(text, review_length, has_image, verified, helpful, overall, model_type):
    """Call API for prediction"""
    url = f"{API_URL}/predict"
    payload = {
        "review": text,
        "review_length": review_length,
        "has_image": has_image,
        "verified": verified,
        "helpful": helpful,
        "overall": overall,
        "model": model_type
    }
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        return {'error': str(e)}
    return {'error': 'Unknown error'}


# Main app
st.title("🕵️‍♀️ Amazon Review Authenticity Checker")
st.markdown("### Compare predictions across three machine learning models")

# Sidebar - Model comparison
with st.sidebar:
    st.header("📊 Model Performance")
    metrics = get_model_metrics()
    
    if metrics:
        for model_key, info in metrics.items():
            with st.expander(f"**{info['name']}**"):
                st.metric("Accuracy", f"{info['accuracy']*100:.2f}%")
                st.metric("F1 Score", f"{info['f1_score']*100:.2f}%")
                st.caption(f"**Speed:** {info['inference_speed']}")
                st.caption(info['description'])
    else:
        st.warning("⚠️ Start the API to see model metrics")

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Enter Review Details")
    user_input = st.text_area("Product Review:", height=150, 
                               placeholder="Enter the review text here...")
    
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        has_image = st.checkbox("Has images?", value=False)
        verified = st.checkbox("Verified Purchase?", value=False)
    with col_b:
        helpful = st.number_input("Helpful votes:", min_value=0, value=0)
        overall = st.slider("Rating:", min_value=1.0, max_value=5.0, value=5.0, step=0.5)
    with col_c:
        review_length = len(user_input.split()) if user_input else 0
        st.metric("Word Count", review_length)

with col2:
    st.subheader("Model Selection")
    model_choice = st.radio(
        "Choose a model:",
        options=['logistic_regression', 'distilbert', 'random_forest'],
        format_func=lambda x: {
            'random_forest': '🌲 Random Forest',
            'logistic_regression': '📈 Logistic Regression (Best)',
            'distilbert': '🤖 DistilBERT'
        }[x],
        index=0
    )
    
    compare_all = st.checkbox("Compare all models", value=False)

# Prediction
if st.button("🔍 Analyze Review", type="primary", use_container_width=True):
    if not user_input.strip():
        st.error("⚠️ Please enter a review text")
    else:
        with st.spinner("Analyzing..."):
            if compare_all:
                # Compare all three models
                st.subheader("📊 Model Comparison Results")
                
                models = ['random_forest', 'logistic_regression', 'distilbert']
                results = {}
                
                for model in models:
                    result = predict_api(user_input, review_length, has_image, 
                                       verified, helpful, overall, model)
                    if 'error' not in result:
                        results[model] = result
                
                if results:
                    # Display results
                    cols = st.columns(len(results))
                    for idx, (model, result) in enumerate(results.items()):
                        with cols[idx]:
                            model_name = {
                                'random_forest': 'Random Forest',
                                'logistic_regression': 'Logistic Regression',
                                'distilbert': 'DistilBERT'
                            }[model]
                            
                            prediction = result['prediction']
                            prob = result['probability']
                            
                            # Color based on prediction
                            if prediction == 'Genuine':
                                st.success(f"**{model_name}**")
                                st.success(f"✅ {prediction}")
                            else:
                                st.error(f"**{model_name}**")
                                st.error(f"❌ {prediction}")
                            
                            st.metric("Confidence", f"{prob*100:.1f}%")
                            
                            # Show probabilities
                            probs = result.get('probabilities', {})
                            st.caption(f"Legit: {probs.get('Genuine', 0)*100:.1f}%")
                            st.caption(f"Fake: {probs.get('Fake', 0)*100:.1f}%")
                    
                    # Consensus
                    st.markdown("---")
                    predictions = [r['prediction'] for r in results.values()]
                    genuine_count = predictions.count('Genuine')
                    fake_count = predictions.count('Fake')
                    
                    if genuine_count > fake_count:
                        st.success(f"🎯 **Consensus: GENUINE** ({genuine_count}/{len(predictions)} models agree)")
                    elif fake_count > genuine_count:
                        st.error(f"🎯 **Consensus: FAKE** ({fake_count}/{len(predictions)} models agree)")
                    else:
                        st.warning(f"⚖️ **Split Decision** - models disagree")
                        
            else:
                # Single model prediction
                result = predict_api(user_input, review_length, has_image, 
                                   verified, helpful, overall, model_choice)
                
                if 'error' in result:
                    st.error(f"Error: {result['error']}")
                else:
                    prediction = result['prediction']
                    prob = result['probability']
                    probs = result.get('probabilities', {})
                    
                    st.subheader("🎯 Prediction Result")
                    
                    col_res1, col_res2 = st.columns([1, 2])
                    
                    with col_res1:
                        if prediction == 'Genuine':
                            st.success(f"### ✅ {prediction}")
                        else:
                            st.error(f"### ❌ {prediction}")
                        
                        st.metric("Confidence", f"{prob*100:.2f}%")
                    
                    with col_res2:
                        st.markdown("**Probability Breakdown:**")
                        st.progress(probs.get('Genuine', 0), text=f"Legit: {probs.get('Genuine', 0)*100:.1f}%")
                        st.progress(probs.get('Fake', 0), text=f"Fake: {probs.get('Fake', 0)*100:.1f}%")

# Footer
st.markdown("---")
st.caption("💡 Tip: Enable 'Compare all models' to see predictions from all three models simultaneously")
