// Authors: Aleksandar Trajković 0071/2022

document.addEventListener("DOMContentLoaded", () => {
    const currencySelects = document.getElementsByClassName("currencyField");
    let loaded = false;

    async function get_currencies() {
        if (loaded) return;
        loaded = true;

        for (const currency of currencySelects) {
            currency.innerHTML = '<option value="" selected>RSD</option>';
        }

        try {
            const response = await fetch("/api/get-currencies", {
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                }});
            if (!response.ok) throw new Error("Network error");
            console.log(response)
            const currencies = await response.json();

            for (const select of currencySelects) {
                select.innerHTML = "";
                if (currencies.length === 0) {
                    select.innerHTML = '<option value="" selected>Nisu pronađene podržane valute</option>';
                } else {
                    var first = true;
                    for (const currency of currencies) {
                        const opt = document.createElement("option");
                        opt.value = currency.id;
                        opt.textContent = currency.naziv;
                        if (first) {
                            first = false;
                            opt.selected = true;
                        }
                        select.appendChild(opt);
                    }
                }
            }
        } catch (err) {
            console.error(err);
            for (const select of currencySelects) {
              select.innerHTML = '<option value="" selected>Greška pri učitavanju valuta</option>';
            }
        }
    }

    for (const select of currencySelects) {
        select.addEventListener("focus", get_currencies)
    }
});