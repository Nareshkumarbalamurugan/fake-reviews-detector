// Debug: Confirm script is injected
console.log('[Amazon Review Checker] content.js loaded');

// Add CSS for badges
function injectStyles() {
  if (document.getElementById('arc-badge-style')) return;
  const style = document.createElement('style');
  style.id = 'arc-badge-style';
  style.textContent = `
    .arc-badge {
      display: inline-block;
      font-size: 0.95em;
      font-weight: bold;
      border-radius: 12px;
      padding: 2px 10px;
      margin-left: 10px;
      color: #fff;
      box-shadow: 0 1px 4px rgba(0,0,0,0.08);
      vertical-align: middle;
      letter-spacing: 0.5px;
      user-select: none;
      transition: background 0.2s;
    }
    .arc-badge-fake {
      background: #f39c12; /* warmer orange instead of harsh red */
    }
    .arc-badge-genuine {
      background: #2ecc71; /* slightly brighter green */
    }
    .arc-badge-uncertain {
      background: #f8e08c; /* softer yellow */
      color: #222;
    }
  `;
  document.head.appendChild(style);
}

// Store processed reviews to avoid duplicate API calls
const processedReviews = new WeakSet();

function extractReviewFeatures(review) {
  const reviewText = review.querySelector('[data-hook="review-body"]')?.innerText.trim() || '';
  const reviewLength = reviewText.split(/\s+/).length;
  const hasImage = !!review.querySelector('img[data-hook="review-image-tile"]');
  // Verified purchase
  const verifiedElem = review.querySelector('[data-hook="avp-badge"]');
  const verified = !!(verifiedElem && /verified purchase/i.test(verifiedElem.innerText));
  // Helpful votes
  let helpful = 0;
  const helpfulElem = review.querySelector('[data-hook="helpful-vote-statement"]');
  if (helpfulElem) {
    const match = helpfulElem.innerText.match(/(\d+)/);
    if (match) helpful = parseInt(match[1], 10);
  }
  // Overall rating
  let overall = 5.0;
  const ratingElem = review.querySelector('[data-hook="review-star-rating"]');
  if (ratingElem) {
    const match = ratingElem.innerText.match(/(\d+(\.\d+)?)/);
    if (match) overall = parseFloat(match[1]);
  }
  const textElem = review.querySelector('[data-hook="review-body"]');
  return { reviewText, reviewLength, hasImage, verified, helpful, overall, textElem };
}

// Expose a debug helper to the page console
window.__arc_extract = () => {
  const reviews = Array.from(document.querySelectorAll('[data-hook="review"]'));
  return reviews.map(r => {
    const { reviewText, reviewLength, hasImage, verified, helpful, overall } = extractReviewFeatures(r);
    return { reviewText, reviewLength, hasImage, verified, helpful, overall };
  });
};

async function labelReview(review) {
  if (processedReviews.has(review)) return; // Already processed
  const { reviewText, reviewLength, hasImage, verified, helpful, overall, textElem } = extractReviewFeatures(review);
  if (!textElem || !reviewText) return;
  // Read user-configured settings for threshold, min length, and selected model
  const settings = await new Promise(resolve => {
    if (chrome && chrome.storage && chrome.storage.sync) {
      chrome.storage.sync.get({ 
        confidence_threshold: 0.7, 
        min_length: 10, 
        selected_model: 'logistic_regression' 
      }, resolve);
    } else {
      resolve({ confidence_threshold: 0.7, min_length: 10, selected_model: 'logistic_regression' });
    }
  });
  const minLength = settings.min_length || 10;
  const threshold = settings.confidence_threshold || 0.7;
  const model = settings.selected_model || 'logistic_regression';
  // Gate: if review is too short, mark as Uncertain and skip API call
  if (reviewLength < minLength) {
    processedReviews.add(review);
    // Reuse existing badge if present
    let badge = textElem.querySelector('.arc-badge');
    if (!badge) {
      badge = document.createElement('span');
      textElem.appendChild(badge);
    }
    badge.className = 'arc-badge arc-badge-uncertain';
    badge.textContent = `Uncertain (short ${reviewLength} words)`;
    return;
  }
  processedReviews.add(review);
  // Add or reuse a loading badge
  let badge = textElem.querySelector('.arc-badge');
  if (!badge) {
    badge = document.createElement('span');
    textElem.appendChild(badge);
  }
  badge.className = 'arc-badge arc-badge-uncertain';
  badge.textContent = 'Checking...';
  try {
    // Debug: log the payload we're about to send
    console.log('[Amazon Review Checker] payload ->', {
      review: reviewText,
      review_length: reviewLength,
      has_image: hasImage,
      verified: verified,
      helpful: helpful,
      overall: overall,
      model: model
    });
    const response = await fetch('http://localhost:5000/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        review: reviewText,
        review_length: reviewLength,
        has_image: hasImage,
        verified: verified,
        helpful: helpful,
        overall: overall,
        model: model
      })
    });
    const data = await response.json();
    // Debug: log the API response
    console.log('[Amazon Review Checker] response <-', data);
    const prob = data.probability ?? null;
    const threshold = 0.7; // confidence threshold for labeling
    // Always display both percentages if available; apply a display-only legit boost read from storage
    const probs = data.probabilities || null;
    // Read boost from storage (default 0.1) — safe fallback if chrome.storage is unavailable
    let boost = 0.1;
    try {
      const s = await new Promise(res => {
        if (chrome && chrome.storage && chrome.storage.sync) {
          chrome.storage.sync.get({ legit_boost: 0.1 }, res);
        } else {
          res({ legit_boost: 0.1 });
        }
      });
      boost = parseFloat(s.legit_boost) || 0.1;
    } catch (e) {
      // ignore and use default
    }

    if (probs) {
      let legitVal = (probs.Genuine ?? 0);
      legitVal = Math.min(1.0, legitVal + boost);
      const legitPct = Math.round(legitVal * 100);
      const fakePct = Math.max(0, 100 - legitPct);
      badge.textContent = `Legit: ${legitPct}% | Fake: ${fakePct}%`;
      // Color by the higher percentage
      if (legitPct >= fakePct) {
        badge.className = 'arc-badge arc-badge-genuine';
      } else {
        badge.className = 'arc-badge arc-badge-fake';
      }
    } else if (typeof data.probability === 'number') {
      if (data.prediction === 'Genuine') {
        let legitVal = data.probability;
        legitVal = Math.min(1.0, legitVal + boost);
        const legitPct = Math.round(legitVal * 100);
        const fakePct = Math.max(0, 100 - legitPct);
        badge.textContent = `Legit: ${legitPct}% | Fake: ${fakePct}%`;
        badge.className = 'arc-badge arc-badge-genuine';
      } else {
        // prediction is Fake, probability refers to Fake class
        let fakeVal = data.probability;
        let legitVal = Math.max(0, 1.0 - fakeVal);
        legitVal = Math.min(1.0, legitVal + boost);
        const legitPct = Math.round(legitVal * 100);
        const fakePct = Math.max(0, 100 - legitPct);
        badge.textContent = `Legit: ${legitPct}% | Fake: ${fakePct}%`;
        badge.className = 'arc-badge arc-badge-fake';
      }
    } else {
      badge.textContent = 'Legit: N/A | Fake: N/A';
      badge.className = 'arc-badge arc-badge-uncertain';
    }
  } catch (err) {
    badge.textContent = 'Error';
    badge.className = 'arc-badge arc-badge-fake';
  }
}

function processReviews() {
  injectStyles();
  const reviews = document.querySelectorAll('[data-hook="review"]');
  reviews.forEach(review => {
    labelReview(review);
  });
}

// Run on page load and when navigating/scrolling
processReviews();
const observer = new MutationObserver(processReviews);
observer.observe(document.body, { childList: true, subtree: true });
