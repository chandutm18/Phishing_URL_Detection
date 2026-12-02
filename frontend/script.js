async function checkURL() {
    const urlInput = document.getElementById("url");
    const result = document.getElementById("result");
    const button = document.querySelector(".checker button");
    const analysis = document.querySelector(".analysis");

    const url = urlInput.value.trim();

    if (url === "") {
        result.textContent = "Please enter a URL!";
        result.style.color = "orange";
        return;
    }

    // Check URL format
    try {
        const website = new URL(url);

        if (website.protocol !== "http:" &&
            website.protocol !== "https:") {
            throw new Error("Invalid URL");
        }
    } catch {
        result.textContent = "Please enter a valid URL starting with http:// or https://";
        result.style.color = "red";
        return;
    }

    // Send URL to Flask backend
    button.disabled = true;
    button.textContent = "Analyzing...";
    result.textContent = "Connecting to machine learning model...";
    result.style.color = "orange";

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Prediction failed");
        }

        const prediction = String(data.prediction || "").toUpperCase();

        if (prediction !== "PHISHING" &&
            prediction !== "LEGITIMATE") {
            throw new Error("Unexpected prediction received from backend");
        }

        // Use backend risk score if available.
        // Otherwise calculate it from prediction confidence.
        let riskScore = Number(data.risk_score);

        if (!Number.isFinite(riskScore)) {
            const confidence = Number(data.confidence);

            if (!Number.isFinite(confidence)) {
                throw new Error("Backend did not return a risk score or confidence");
            }

            riskScore = prediction === "PHISHING"
                ? confidence
                : 100 - confidence;
        }

        riskScore = Math.max(0, Math.min(100, riskScore));

        let threatLevel = data.threat_level;

        if (!threatLevel) {
            threatLevel = riskScore <= 30
                ? "LOW"
                : riskScore <= 69
                    ? "MEDIUM"
                    : "HIGH";
        }

        // Display prediction
        result.textContent = "Analysis completed successfully!";
        result.style.color = "lightgreen";

        const paragraphs = analysis.querySelectorAll("p");

        paragraphs[0].textContent = "Analyzed URL: " + url;

        paragraphs[1].textContent =
            "Prediction: " + prediction +
            " | Risk Score: " + riskScore.toFixed(2) + "/100" +
            " | Threat Level: " + String(threatLevel).toUpperCase();

        paragraphs[1].style.color =
            prediction === "PHISHING" ? "red" : "green";

    } catch (error) {
        result.textContent = "Error: " + error.message;
        result.style.color = "red";

        analysis.querySelectorAll("p")[1].textContent =
            "Unable to complete analysis. Check that the Flask backend and ML model are running.";
    } finally {
        button.disabled = false;
        button.textContent = "Check URL";
    }
}