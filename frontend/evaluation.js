const $ = id => document.getElementById(id);

const pct = value =>
    value == null ? "—" : `${(value * 100).toFixed(2)}%`;

const decimal = value =>
    value == null ? "—" : Number(value).toFixed(4);

const ms = value =>
    value == null ? "—" : `${Number(value).toFixed(2)} ms`;

const languageNames = {
    en: "English",
    hi: "Hindi",
    mr: "Marathi",
    ta: "Tamil"
};

const conditionNames = {
    D001: "Brown Spot",
    D002: "Rice Blast",
    D003: "Bacterial Leaf Blight",
    D004: "Rice Tungro",
    D005: "Yellow Stem Borer",
    D006: "False Smut",
    D007: "Bacterial Leaf Streak",
    D008: "Bacterial Panicle Blight",
    D009: "Downy Mildew",
    D010: "Rice Hispa",
    D011: "Healthy Rice"
};

function element(tag, className, text) {
    const node = document.createElement(tag);

    if (className) node.className = className;
    if (text != null) node.textContent = text;

    return node;
}

function metric(container, label, value, note = "") {
    const card = element("div", "metric");

    card.append(
        element("div", "metric-label", label),
        element("div", "metric-value", value),
        element("div", "metric-note", note)
    );

    $(container).appendChild(card);
}

function bar(container, label, value, className) {
    const row = element("div", "bar-row");
    const track = element("div", "bar-track");
    const fill = element("div", `bar-fill ${className}`);

    fill.style.width =
        `${Math.max(0, Math.min(100, value * 100))}%`;

    track.appendChild(fill);

    row.append(
        element("span", "", label),
        track,
        element("span", "", pct(value))
    );

    container.appendChild(row);
}

function comparison(containerId, title, v1, v2,
                    label1 = "V1", label2 = "V2") {

    const group = element("div", "chart-group");

    group.appendChild(
        element("div", "chart-label", title)
    );

    bar(group, label1, v1, "v1");
    bar(group, label2, v2, "v2");

    $(containerId).appendChild(group);
}

function tableRow(container, values) {
    const row = document.createElement("tr");

    values.forEach(value => {
        row.appendChild(element("td", "", value));
    });

    $(container).appendChild(row);
}

function indexNode(name, count, weight) {
    const node = element("div", "node", name);

    node.appendChild(
        element(
            "small",
            "",
            `${count} vectors · ${Math.round(weight * 100)}% weight`
        )
    );

    $("index-nodes").appendChild(node);
}

async function fetchJSON(url) {
    const response = await fetch(url);

    if (!response.ok) {
        throw new Error(`${url}: HTTP ${response.status}`);
    }

    return response.json();
}

async function loadDashboard() {
    try {
        const [health, data] = await Promise.all([
            fetchJSON("/api/v1/health"),
            fetchJSON("/api/v1/evaluation")
        ]);

        const fresh = data.fresh_benchmark;
        const v1 = fresh.methods.v1;
        const v2 = fresh.methods.v2;
        const guard = data.domain_guard_analysis;
        const overall = v2.overall;

        metric("system-metrics", "Indexed vectors",
            health.indexed_documents, "Three retrieval indexes");

        metric("system-metrics", "Embedding dimensions",
            health.embedding_dimensions, health.embedding_model);

        metric("system-metrics", "Supported languages",
            health.supported_languages.length,
            health.supported_languages.join(", "));

        metric("system-metrics", "Rice conditions",
            health.unique_conditions, "Includes healthy reference");

        metric("performance-metrics", "Hit@1",
            pct(overall.hit_at_1), "Fresh benchmark");

        metric("performance-metrics", "Recall@3",
            pct(overall.recall_at_3), "Fresh benchmark");

        metric("performance-metrics", "MRR@3",
            decimal(overall.mrr_at_3), "Fresh benchmark");

        metric("performance-metrics", "Domain rejection",
            pct(guard.rejection_accuracy), "Post-hoc analysis");

        indexNode("English Index",
            health.english_index, health.english_weight);

        indexNode("Multilingual Index",
            health.multilingual_index, health.multilingual_weight);

        indexNode("Symptom Index",
            health.symptom_index, health.symptom_weight);

        comparison("comparison", "Hit@1",
            v1.overall.hit_at_1, overall.hit_at_1);

        comparison("comparison", "Recall@3",
            v1.overall.recall_at_3, overall.recall_at_3);

        comparison("comparison", "MRR@3 (percentage scale)",
            v1.overall.mrr_at_3, overall.mrr_at_3);

        for (const [lang, values] of
             Object.entries(v2.by_language)) {

            tableRow("language-table", [
                languageNames[lang] || lang,
                pct(values.hit_at_1),
                pct(values.recall_at_3),
                decimal(values.mrr_at_3)
            ]);
        }

        comparison(
            "guard-comparison",
            "Out-of-scope rejection",
            overall.rejection_accuracy,
            guard.rejection_accuracy,
            "Before",
            "After"
        );

        const categoryNames = {
            unrelated: "Unrelated queries",
            other_crop: "Other crops",
            unsupported_rice: "Unsupported rice topics"
        };

        for (const [category, values] of
             Object.entries(guard.categories)) {

            const group = element("div", "chart-group");

            group.appendChild(
                element(
                    "div",
                    "chart-label",
                    categoryNames[category] || category
                )
            );

            bar(
                group,
                `${values.rejected}/${values.total}`,
                values.rejected / values.total,
                "v2"
            );

            $("guard-categories").appendChild(group);
        }

        metric("latency-metrics", "Mean local retrieval",
            ms(overall.local_retrieval_latency.mean_ms));

        metric("latency-metrics", "P95 local retrieval",
            ms(overall.local_retrieval_latency.p95_ms));

        metric("latency-metrics", "Median end-to-end",
            ms(overall.live_total_latency.median_ms));

        metric("latency-metrics", "P95 end-to-end",
            ms(overall.live_total_latency.p95_ms));

        for (const [id, values] of
             Object.entries(v2.by_condition)) {

            tableRow("condition-table", [
                conditionNames[id] || id,
                pct(values.hit_at_1),
                pct(values.recall_at_3),
                decimal(values.mrr_at_3)
            ]);
        }

        $("status").textContent =
            `Evaluation loaded successfully | ` +
            `Retrieval V${health.retrieval_version} | ` +
            `Threshold: ${health.relevance_threshold}`;

    } catch (error) {
        $("status").textContent =
            `Unable to load evaluation: ${error.message}`;

        console.error(error);
    }
}

loadDashboard();
