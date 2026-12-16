const symptoms = [
    {
        id: "S01",
        icon: "🟤",
        labels: ["Brown spots", "भूरे धब्बे", "तपकिरी डाग", "பழுப்பு புள்ளிகள்"],
        query: "Circular brown spots on rice leaves"
    },
    {
        id: "S02",
        icon: "🍂",
        labels: ["Yellow leaves", "पीले पत्ते", "पिवळी पाने", "மஞ்சள் இலைகள்"],
        query: "Yellow orange rice leaves"
    },
    {
        id: "S03",
        icon: "🌿",
        labels: ["Spindle lesions", "लंबे धब्बे", "लांबट डाग", "நீண்ட புள்ளிகள்"],
        query: "Spindle shaped lesions on rice leaves"
    },
    {
        id: "S04",
        icon: "🥀",
        labels: ["Dry leaf tips", "सूखे पत्तों के सिरे", "वाळलेली पानांची टोके", "உலர்ந்த இலை நுனிகள்"],
        query: "Rice leaf tips and margins drying"
    },
    {
        id: "S05",
        icon: "🌱",
        labels: ["Dry central shoot", "सूखा मध्य तना", "वाळलेला मधला कोंब", "உலர்ந்த நடுத்தண்டு"],
        query: "Central shoot of rice plant drying and dying"
    },
    {
        id: "S06",
        icon: "🌾",
        labels: ["Affected grains", "प्रभावित दाने", "बाधित दाणे", "பாதிக்கப்பட்ட தானியங்கள்"],
        query: "Yellow orange green fungal balls on rice grains"
    }
];

const languages = ["en", "hi", "mr", "ta"];

const translations = {
    en: [
        "What's happening to your crop?",
        "Search agricultural information in your language.",
        "Describe your symptoms",
        "Example: Rice leaves have brown spots",
        "Search symptoms",
        "Select visible symptoms",
        "Select one or more symptoms.",
        "Find matching conditions",
        "Matching conditions"
    ],
    hi: [
        "आपकी फसल में क्या समस्या है?",
        "अपनी भाषा में कृषि जानकारी खोजें।",
        "लक्षण बताएं",
        "उदाहरण: धान के पत्तों पर भूरे धब्बे हैं",
        "लक्षण खोजें",
        "दिखाई देने वाले लक्षण चुनें",
        "एक या अधिक लक्षण चुनें।",
        "संबंधित जानकारी खोजें",
        "संबंधित समस्याएं"
    ],
    mr: [
        "तुमच्या पिकाला काय झाले आहे?",
        "तुमच्या भाषेत कृषी माहिती शोधा.",
        "लक्षणे सांगा",
        "उदाहरण: भाताच्या पानांवर तपकिरी डाग आहेत",
        "लक्षणे शोधा",
        "दिसणारी लक्षणे निवडा",
        "एक किंवा अधिक लक्षणे निवडा.",
        "संबंधित माहिती शोधा",
        "संबंधित समस्या"
    ],
    ta: [
        "உங்கள் பயிருக்கு என்ன பிரச்சனை?",
        "உங்கள் மொழியில் விவசாய தகவலைத் தேடுங்கள்.",
        "அறிகுறிகளை விவரிக்கவும்",
        "உதாரணம்: நெல் இலைகளில் பழுப்பு புள்ளிகள்",
        "அறிகுறிகளைத் தேடு",
        "தெரியும் அறிகுறிகளைத் தேர்ந்தெடுக்கவும்",
        "ஒன்று அல்லது அதற்கு மேற்பட்ட அறிகுறிகளைத் தேர்ந்தெடுக்கவும்.",
        "தொடர்புடைய தகவலைத் தேடு",
        "தொடர்புடைய நிலைகள்"
    ]
};

symptoms.push(...[
  {
    "id": "S07",
    "icon": "🌿",
    "labels": [
      "Narrow leaf streaks",
      "पत्तों पर पतली धारियां",
      "पानांवर अरुंद पट्टे",
      "குறுகிய இலைக்கோடுகள்"
    ],
    "query": "Narrow translucent water soaked streaks between rice leaf veins"
  },
  {
    "id": "S08",
    "icon": "🌾",
    "labels": [
      "Discolored grains",
      "बदरंग दाने",
      "दाण्यांचा बदललेला रंग",
      "நிறம் மாறிய தானியங்கள்"
    ],
    "query": "Rice grains discoloration and poor grain filling"
  },
  {
    "id": "S09",
    "icon": "🍃",
    "labels": [
      "Malformed pale leaves",
      "पीले विकृत पत्ते",
      "फिकट विकृत पाने",
      "வெளிர் சிதைந்த இலைகள்"
    ],
    "query": "Pale yellow rice leaves with malformed leaves and distorted growth"
  },
  {
    "id": "S10",
    "icon": "🌱",
    "labels": [
      "White parallel streaks",
      "सफेद समानांतर धारियां",
      "पांढरे समांतर पट्टे",
      "வெள்ளை இணையான கோடுகள்"
    ],
    "query": "White parallel streaks on rice leaves caused by scraping of leaf tissue"
  }
]);

const selected = new Set();
const $ = id => document.getElementById(id);

let lastResponse = null;
let searchFailed = false;

function currentLanguage() {
    return $("language").value;
}

function messages() {
    return localizedMessages[currentLanguage()];
}

function addText(parent, tag, value, className) {
    const element = document.createElement(tag);
    element.textContent = value;

    if (className) {
        element.className = className;
    }

    parent.appendChild(element);
    return element;
}

function createImage(folder, number, alt) {
    const image = document.createElement("img");

    image.src =
        `assets/images/${folder}/sample_${number}.jpg`;

    image.alt = alt;
    image.loading = "lazy";

    image.addEventListener("error", () => {
        const placeholder = document.createElement("div");

        placeholder.className = "image-placeholder";
        placeholder.setAttribute("role", "img");
        placeholder.setAttribute("aria-label", alt);

        placeholder.textContent = "🌾";

        image.replaceWith(placeholder);
    }, { once: true });

    return image;
}

function renderSymptoms() {
    const lang = currentLanguage();
    const index = languages.indexOf(lang);

    $("symptom-grid").replaceChildren();

    symptoms.forEach(symptom => {

        const button = document.createElement("button");

        button.className = "symptom-card";

        button.classList.toggle(
            "selected",
            selected.has(symptom.id)
        );

        button.setAttribute(
            "aria-pressed",
            String(selected.has(symptom.id))
        );

        const folder = symptomImageFolders[symptom.id];

        if (folder) {
            const image = createImage(
                folder,
                1,
                symptom.labels[index]
            );

            image.className = "symptom-photo";
            button.appendChild(image);
        } else {
            addText(
                button,
                "span",
                symptom.icon,
                "symptom-icon"
            );
        }

        addText(
            button,
            "span",
            symptom.labels[index],
            "symptom-label"
        );

        button.onclick = () => {

            if (selected.has(symptom.id)) {
                selected.delete(symptom.id);
            } else {
                selected.add(symptom.id);
            }

            renderSymptoms();
        };

        $("symptom-grid").appendChild(button);
    });
}

function renderResults() {

    const lang = currentLanguage();
    const m = messages();


    $("results").replaceChildren();
    $("message").classList.remove("domain-warning");

    $("performance").textContent = "";

    if (searchFailed) {
        $("message").textContent = m.error;
        return;
    }

    if (!lastResponse) return;

    const data = lastResponse;


    const domain = data.domain_validation;
    const blocked = domain?.allowed === false;

    $("message").classList.toggle(
        "domain-warning",
        blocked || !data.is_relevant
    );

    $("message").textContent = blocked
        ? getDomainMessage(domain.reason, lang)
        : data.is_relevant
            ? m.found
            : m.empty;


    data.results.forEach(result => {

        const translation =
            diseaseTranslations[result.id]?.[lang];

        const name = translation
            ? translation[0] : result.name;

        const category = translation
            ? translation[1] : result.category;

        const description = translation
            ? translation[2] : result.text;

        const card = document.createElement("article");
        card.className = "result-card";

        addText(
            card,
            "div",
            `${m.rank} ${result.rank} · ${category}`,
            "result-meta"
        );

        addText(card, "h3", name);
        addText(card, "p", description);

        const folder = diseaseImageFolders[result.id];

        if (folder) {

            const gallery = document.createElement("div");
            gallery.className = "image-gallery";

            for (let i = 1; i <= 3; i++) {

                const image = createImage(
                    folder,
                    i,
                    `${name} - ${m.image} ${i}`
                );

                const link = document.createElement("a");
                link.href = image.src;
                link.target = "_blank";
                link.rel = "noopener noreferrer";

                link.appendChild(image);
                gallery.appendChild(link);
            }

            card.appendChild(gallery);

            addText(
                card, "p",
                m.source,
                "result-meta"
            );
        }


        const technical = document.createElement("details");

        technical.className = "technical-details";

        addText(
            technical,
            "summary",
            domainMessages[lang].technical
        );

        addText(
            technical,
            "p",
            `${m.rank}: ${result.rank}`
        );

        if (Number.isFinite(result.similarity)) {

            addText(
                technical,
                "p",
                `${m.similarity}: ${result.similarity.toFixed(4)}`
            );
        }

        addText(
            technical,
            "p",
            "Model: " + data.model
        );


        renderKnowledge(card, result);
        card.appendChild(technical);


        addText(card, "p", m.notice, "result-meta");

        $("results").appendChild(card);
    });

    $("performance").textContent =
        `${m.time}: ${data.total_latency_ms} ms | ${data.model}`;
}

function renderHealthyReference() {

    let section = $("healthy-reference");

    if (!section) {
        section = document.createElement("section");
        section.id = "healthy-reference";
        section.className = "panel";

        document.querySelector(".notice").before(section);
    }

    section.replaceChildren();

    addText(section, "h3", messages().healthy);

    const gallery = document.createElement("div");
    gallery.className = "image-gallery";

    for (let i = 1; i <= 3; i++) {
        const image = createImage(
            "normal", i, messages().healthy
        );

        const link = document.createElement("a");
        link.href = image.src;
        link.target = "_blank";
        link.rel = "noopener noreferrer";

        link.appendChild(image);
        gallery.appendChild(link);
    }

    section.appendChild(gallery);

    addText(
        section, "p",
        messages().source,
        "result-meta"
    );
}

function applyLanguage() {

    const lang = currentLanguage();
    const t = translations[lang];
    const m = messages();

    document.documentElement.lang = lang;

    $("hero-title").textContent = t[0];
    $("hero-description").textContent = t[1];
    $("search-title").textContent = t[2];
    $("query").placeholder = t[3];
    $("search-btn").textContent = t[4];
    $("visual-title").textContent = t[5];
    $("visual-description").textContent = t[6];
    $("visual-search-btn").textContent = t[7];
    $("results-title").textContent = t[8];

    $("loading").textContent = m.loading;


    $("main-notice").textContent = m.notice;

    $("crop-scope").textContent =
        domainMessages[lang].scope;

    $("visual-notice").textContent =
        domainMessages[lang].visualNotice;


    localStorage.setItem("bharatsearch-language", lang);

    renderSymptoms();
    renderHealthyReference();
    renderResults();
}

async function search(query) {

    query = query.trim();

    if (query.length < 2) {
        alert(messages().input);
        return;
    }

    $("loading").classList.remove("hidden");
    $("results-section").classList.add("hidden");

    $("search-btn").disabled = true;
    $("visual-search-btn").disabled = true;

    lastResponse = null;
    searchFailed = false;

    try {

        const response = await fetch("/api/v1/search", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                query: query,
                top_k: 3
            })
        });

        if (!response.ok) {
            throw new Error("Search unavailable");
        }

        lastResponse = await response.json();

    } catch (error) {

        searchFailed = true;

    } finally {

        renderResults();

        $("loading").classList.add("hidden");
        $("results-section").classList.remove("hidden");

        $("search-btn").disabled = false;
        $("visual-search-btn").disabled = false;

        $("results-section").scrollIntoView({
            behavior: "smooth"
        });
    }
}

$("search-btn").onclick = () => {
    search($("query").value);
};

$("visual-search-btn").onclick = () => {

    const query = symptoms
        .filter(s => selected.has(s.id))
        .map(s => s.query)
        .join(". ");

    if (!query) {
        alert(messages().select);
        return;
    }

    search(query);
};

$("language").onchange = applyLanguage;

const savedLanguage =
    localStorage.getItem("bharatsearch-language");

if (languages.includes(savedLanguage)) {
    $("language").value = savedLanguage;
}

applyLanguage();

function renderKnowledge(card, result) {

    const lang = currentLanguage();
    const labels = knowledgeLabels[lang];

    const originalKnowledge = result.knowledge;

    const translatedKnowledge =
        knowledgeTranslations[result.id]?.[lang];

    const knowledge = originalKnowledge
        ? {
            ...originalKnowledge,
            ...(translatedKnowledge || {})
        }
        : null;


    const container = document.createElement("div");
    container.className = "knowledge-section";

    if (!knowledge || knowledge.status === "pending") {
        addText(
            container, "p",
            labels.pending,
            "knowledge-notice"
        );
        card.appendChild(container);
        return;
    }

    if (lang !== "en" && !translatedKnowledge) {
        addText(
            container, "p",
            labels.english,
            "knowledge-notice"
        );
    }

    const sections = [
        [labels.parts, localizePlantParts(
            result.affected_plant_parts, lang
        )],
        [labels.cause, knowledge.cause],
        [labels.prevention, knowledge.prevention],
        [labels.management, knowledge.management]
    ];

    sections.forEach(([heading, content]) => {

        if (!content || content.length === 0) return;

        const details = document.createElement("details");
        details.className = "knowledge-details";

        addText(details, "summary", heading);

        if (Array.isArray(content)) {

            const list = document.createElement("ul");

            content.forEach(item => {
                addText(list, "li", item);
            });

            details.appendChild(list);

        } else {
            addText(details, "p", content);
        }

        container.appendChild(details);
    });

    if (knowledge.sources?.length) {

        const details = document.createElement("details");
        details.className = "knowledge-details";

        addText(details, "summary", labels.sources);

        knowledge.sources.forEach(source => {

            if (!source.url?.startsWith("https://")) return;

            const link = document.createElement("a");

            link.href = source.url;
            link.textContent = source.title;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.className = "knowledge-source";

            details.appendChild(link);
        });

        container.appendChild(details);
    }

    addText(
        container, "p",
        labels.review,
        "knowledge-notice"
    );

    card.appendChild(container);
}
