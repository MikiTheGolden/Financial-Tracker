// Authors: Aleksandar Trajković 0071/2022

function attach_form_api_request(url, success, failure, receiveJson = true) {
    document.getElementById("form").addEventListener("submit", async (e) => {
        e.preventDefault(); // prevent normal form submission

        const formData = new FormData(e.target); // automatically collects all form fields
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "X-Requested-With": "XMLHttpRequest",
                "X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]').value
            },
            body: formData
        });

        if (receiveJson) {
            const data = await response.json();
            if (!response.ok) {
                failure(data)
            } else {
                success(data)
            }
        } else {
            if (!response.ok) {
                failure(response)
            } else {
                success(response)
            }
        }
    });
}
