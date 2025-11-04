document.getElementById('checkBtn').addEventListener('click', async () => {
  const review = document.getElementById('review').value;
  const model = document.getElementById('modelSelect').value || 'logistic_regression';
  const confidence = parseFloat(document.getElementById('confidence').value) || 0.7;
  const minLength = parseInt(document.getElementById('minLength').value) || 10;
  const legitBoost = parseFloat(document.getElementById('legitBoost').value) || 0.0;
  // Persist settings including selected model
  if (chrome && chrome.storage && chrome.storage.sync) {
    chrome.storage.sync.set({ 
      confidence_threshold: confidence, 
      min_length: minLength, 
      legit_boost: legitBoost,
      selected_model: model 
    });
  }
  const hasImage = document.getElementById('hasImage').checked ? 1 : 0;
  const verified = document.getElementById('verified').checked ? 1 : 0;
  const helpful = parseFloat(document.getElementById('helpful').value) || 0;
  const overall = parseFloat(document.getElementById('overall').value) || 5.0;
  const review_length = review.trim().split(/\s+/).length;
  const resultDiv = document.getElementById('result');
  resultDiv.textContent = 'Checking...';
  try {
    const response = await fetch('http://localhost:5000/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        review,
        review_length,
        has_image: hasImage,
        verified,
        helpful,
        overall,
        model
      })
    });
    const data = await response.json();
    // Show both Legit and Fake percentages when available
    const probs = data.probabilities || null;
    if (probs) {
      let legitVal = (probs.Genuine ?? 0);
      const fakeVal = (probs.Fake ?? 0);
      // Apply display-only boost if configured
      const boost = parseFloat(document.getElementById('legitBoost')?.value) || 0.0;
      legitVal = Math.min(1.0, legitVal + boost);
      const legit = Math.round(legitVal * 100);
      const fake = Math.max(0, 100 - legit);
      resultDiv.textContent = `Legit: ${legit}%  |  Fake: ${fake}%`;
    } else if (typeof data.probability === 'number') {
      // If only a single probability is present, derive the other
      if (data.prediction === 'Genuine') {
        const legit = Math.round((data.probability) * 100);
        const boost = parseFloat(document.getElementById('legitBoost')?.value) || 0.0;
        const boostedLegit = Math.min(100, Math.round((legit/100 + boost) * 100));
        const fake = Math.max(0, 100 - boostedLegit);
        resultDiv.textContent = `Legit: ${boostedLegit}%  |  Fake: ${fake}%`;
      } else {
        const boost = parseFloat(document.getElementById('legitBoost')?.value) || 0.0;
        const boostedFake = Math.round((data.probability) * 100);
        const legit = Math.max(0, 100 - boostedFake);
        const boostedLegit = Math.min(100, Math.round((legit/100 + boost) * 100));
        const fake = Math.max(0, 100 - boostedLegit);
        resultDiv.textContent = `Legit: ${boostedLegit}%  |  Fake: ${fake}%`;
      }
    } else {
      resultDiv.textContent = `Summary: ${data.prediction}`;
    }
  } catch (err) {
    resultDiv.textContent = 'Error connecting to API.';
  }
});

// Load stored settings on popup open
document.addEventListener('DOMContentLoaded', () => {
  if (chrome && chrome.storage && chrome.storage.sync) {
    chrome.storage.sync.get({ 
      confidence_threshold: 0.7, 
      min_length: 10, 
      legit_boost: 0.1,
      selected_model: 'logistic_regression' 
    }, (items) => {
      document.getElementById('confidence').value = items.confidence_threshold;
      document.getElementById('minLength').value = items.min_length;
      document.getElementById('legitBoost').value = items.legit_boost;
      document.getElementById('modelSelect').value = items.selected_model;
    });
  }
});
