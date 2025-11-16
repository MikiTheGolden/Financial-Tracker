// Authors: Aleksandar Trajković 0071/2022

async function send_ajax_request(method, url, onSuccess, onFailure, ...args){
    if (args.length % 2 !== 0) {
        console.error("Arguments must be in key-value pairs");
        return;
    }

    const params = {};
    for (let i = 0; i < args.length; i += 2) {
        params[args[i]] = args[i + 1];
    }

    let body = null;
    let headers = {
        "Content-Type": "application/json",
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]')?.value || ""
    };

    if (method.toUpperCase() === "GET") {
        const query = new URLSearchParams(params).toString();
        if (query) url += (url.includes("?") ? "&" : "?") + query;
    }

    try {
        const response = await fetch(url, {
            method,
            headers,
            body: method.toUpperCase() === "GET" ? null : JSON.stringify(params)
        });

        const data = await response.json();

        if (response.ok) {
            onSuccess(data);
        } else {
            onFailure(data);
        }
    } catch (error) {
        console.error("AJAX request failed:", error);
        onFailure({ message: "Greška na mreži ili pri parsiranju" });
    }
}

async function send_ajax_request_unformatted(method, url, onSuccess, onFailure, ...args){
    if (args.length % 2 !== 0) {
        console.error("Arguments must be in key-value pairs");
        return;
    }

    const params = {};
    for (let i = 0; i < args.length; i += 2) {
        params[args[i]] = args[i + 1];
    }

    let body = null;
    let headers = {
        "Content-Type": "application/json",
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]')?.value || ""
    };

    if (method.toUpperCase() === "GET") {
        const query = new URLSearchParams(params).toString();
        if (query) url += (url.includes("?") ? "&" : "?") + query;
    }

    try {
        const response = await fetch(url, {
            method,
            headers,
            body: method.toUpperCase() === "GET" ? null : JSON.stringify(params)
        });

        if (response.ok) {
            onSuccess(response);
        } else {
            onFailure(response);
        }
    } catch (error) {
        console.error("AJAX request failed:", error);
        onFailure({ message: "Greška na mreži ili pri parsiranju" });
    }
}