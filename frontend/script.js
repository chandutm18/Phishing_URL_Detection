function checkURL() {

    let url = document.getElementById("url").value.trim();

    let result = document.getElementById("result");

    if (url === "") {
        result.innerHTML = "Please enter a URL!";
        result.style.color = "orange";
        return;
    }

    try {
        let website = new URL(url);

        if (website.protocol !== "http:" &&
            website.protocol !== "https:") {
            throw new Error("Invalid URL");
        }

        result.innerHTML = "Valid URL format! Ready for analysis.";
        result.style.color = "lightgreen";

    } catch {
        result.innerHTML = "Please enter a valid URL!";
        result.style.color = "red";
    }
}