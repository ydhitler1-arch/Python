(() => {
  "use strict";

  const fileInput = document.getElementById("customers-file");
  const searchInput = document.getElementById("customer-search");
  const cityFilter = document.getElementById("city-filter");
  const status = document.getElementById("load-status");
  const requiredFields = ["customer_id", "customer_name", "email", "city", "signup_date"];
  let customers = [];

  function parseCsv(text) {
    const records = [];
    let record = [];
    let field = "";
    let quoted = false;
    const source = text.replace(/^\uFEFF/, "");

    for (let index = 0; index < source.length; index += 1) {
      const character = source[index];
      if (quoted) {
        if (character === '"' && source[index + 1] === '"') {
          field += '"';
          index += 1;
        } else if (character === '"') {
          quoted = false;
        } else {
          field += character;
        }
      } else if (character === '"' && field.length === 0) {
        quoted = true;
      } else if (character === ",") {
        record.push(field);
        field = "";
      } else if (character === "\n" || character === "\r") {
        if (character === "\r" && source[index + 1] === "\n") index += 1;
        record.push(field);
        records.push(record);
        record = [];
        field = "";
      } else {
        field += character;
      }
    }

    if (field.length || record.length) {
      record.push(field);
      records.push(record);
    }

    const headers = records.shift() || [];
    return records
      .filter((row) => row.some((value) => value.length))
      .map((row) => Object.fromEntries(headers.map((header, index) => [header, row[index] || ""])));
  }

  function setStatus(message, isError = false) {
    status.textContent = message;
    status.dataset.error = String(isError);
  }

  function addBar(container, label, value, max, color = "#315ee8") {
    const row = document.createElement("div");
    row.className = "bar-row";
    const name = document.createElement("span");
    name.textContent = label;
    const track = document.createElement("div");
    track.className = "bar-track";
    const bar = document.createElement("div");
    bar.className = "bar";
    bar.style.width = `${max ? Math.max(2, (value / max) * 100) : 0}%`;
    bar.style.backgroundColor = color;
    track.append(bar);
    const amount = document.createElement("span");
    amount.className = "bar-value";
    amount.textContent = value.toLocaleString();
    row.append(name, track, amount);
    container.append(row);
  }

  function render() {
    const query = searchInput.value.trim().toLowerCase();
    const city = cityFilter.value;
    const filtered = customers.filter((customer) => {
      const matchesCity = !city || customer.city === city;
      const matchesQuery =
        !query ||
        [customer.customer_id, customer.customer_name, customer.email]
          .some((value) => value.toLowerCase().includes(query));
      return matchesCity && matchesQuery;
    });

    document.getElementById("customer-total").textContent = customers.length.toLocaleString();
    document.getElementById("city-total").textContent = new Set(customers.map((row) => row.city)).size.toLocaleString();
    document.getElementById("matching-total").textContent = filtered.length.toLocaleString();
    document.getElementById("table-count").textContent =
      `Showing ${Math.min(filtered.length, 50).toLocaleString()} of ${filtered.length.toLocaleString()} matching customers`;

    const tableBody = document.getElementById("customer-rows");
    tableBody.replaceChildren();
    filtered.slice(0, 50).forEach((customer) => {
      const row = document.createElement("tr");
      [customer.customer_id, customer.customer_name, customer.email, customer.city, customer.signup_date]
        .forEach((value) => {
          const cell = document.createElement("td");
          cell.textContent = value;
          row.append(cell);
        });
      tableBody.append(row);
    });

    const cities = new Map();
    const months = new Map();
    filtered.forEach((customer) => {
      cities.set(customer.city, (cities.get(customer.city) || 0) + 1);
      const month = customer.signup_date.slice(0, 7);
      months.set(month, (months.get(month) || 0) + 1);
    });

    const cityOptions = cityFilter.value;
    cityFilter.replaceChildren(new Option("All cities", ""));
    [...new Set(customers.map((row) => row.city))].sort().forEach((value) => {
      cityFilter.add(new Option(value, value));
    });
    cityFilter.value = cityOptions;

    const cityChart = document.getElementById("city-chart");
    cityChart.replaceChildren();
    const cityEntries = [...cities.entries()].sort((a, b) => b[1] - a[1]);
    cityEntries.forEach(([name, count]) => addBar(cityChart, name, count, cityEntries[0]?.[1] || 0));

    const signupChart = document.getElementById("signup-chart");
    signupChart.replaceChildren();
    const monthEntries = [...months.entries()].sort(([a], [b]) => a.localeCompare(b));
    const maxSignups = Math.max(...monthEntries.map((entry) => entry[1]), 0);
    monthEntries.slice(-18).forEach(([month, count]) => addBar(signupChart, month, count, maxSignups, "#14845c"));
  }

  async function loadText(text, label) {
    const rows = parseCsv(text);
    if (!rows.length || requiredFields.some((field) => !(field in rows[0]))) {
      throw new Error("CSV must include customer_id, customer_name, email, city, and signup_date columns.");
    }
    customers = rows;
    const cities = [...new Set(customers.map((row) => row.city))].length;
    setStatus(`Loaded ${customers.length.toLocaleString()} customers across ${cities} cities from ${label}.`);
    render();
  }

  fileInput.addEventListener("change", async () => {
    const file = fileInput.files && fileInput.files[0];
    if (!file) return;
    try {
      await loadText(await file.text(), file.name);
    } catch (error) {
      setStatus(error.message, true);
    }
  });
  searchInput.addEventListener("input", render);
  cityFilter.addEventListener("change", render);

  fetch("./customers_10000.csv")
    .then((response) => {
      if (!response.ok) throw new Error("Customer CSV is not available over HTTP.");
      return response.text();
    })
    .then((text) => loadText(text, "customers_10000.csv"))
    .catch(() => setStatus("Choose customers_10000.csv to load data when opening this page directly."));
})();
