
function createPlaceholder(message, variant, width = 630, height = 880)
{
    const palette = variant === "error"
        ? { background: "#3b202b", border: "#d97883", accent: "#f0a0a8" }
        : { background: "#29243a", border: "#776b91", accent: "#c9a7ff" };

    const svg = `
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}">
            <rect width="${width}" height="${height}" rx="28" fill="${palette.background}" />
            <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="14" fill="none" stroke="${palette.border}" stroke-width="3" stroke-dasharray="8 6" />
            <rect x="${width / 2 - 12}" y="${height / 2 - 15}" width="24" height="30" rx="4" fill="none" stroke="${palette.accent}" stroke-width="2" />
            <path d="M${width / 2 - 7} ${height / 2 + 7} L${width / 2} ${height / 2} L${width / 2 + 7} ${height / 2 + 5}" fill="none" stroke="${palette.accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
            <text x="${width / 2}" y="${height / 2 + 34}" fill="${palette.accent}" font-family="Arial, sans-serif" font-size="7" text-anchor="middle">${message}</text>
        </svg>`;

    return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`;
}

function createMetadataPlaceholder(message, variant)
{
    const palette = variant === "error"
        ? { background: "#58313d", border: "#e58d9a", accent: "#ffd0d5" }
        : { background: "#403657", border: "#aa91d5", accent: "#eadcff" };

    const svg = `
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 550 320">
            <rect width="550" height="320" rx="14" fill="${palette.background}" fill-opacity="0.35" />
            <rect x="5" y="5" width="540" height="310" rx="10" fill="none" stroke="${palette.border}" stroke-width="4" stroke-dasharray="10 7" />
            <rect x="220" y="45" width="110" height="90" rx="10" fill="none" stroke="${palette.accent}" stroke-width="8" />
            <path d="M238 120 L265 90 L285 112 L312 78" fill="none" stroke="${palette.accent}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" />
            <circle cx="300" cy="68" r="9" fill="${palette.accent}" />
            <text x="275" y="205" fill="${palette.accent}" font-family="Arial, sans-serif" font-size="30" font-weight="bold" text-anchor="middle">${message}</text>
        </svg>`;

    return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`;
}

const missingImage = createPlaceholder("Immagine da aggiungere", "missing");
const brokenImage = createPlaceholder("Immagine non disponibile", "error");

const missingMetadataImage = createMetadataPlaceholder(
    "Immagine da aggiungere",
    "missing"
);

const brokenMetadataImage = createMetadataPlaceholder(
    "Immagine non disponibile",
    "error"
);

export function setCardImage(imageElement, card, loading = "lazy")
{
    imageElement.alt = card.name;
    imageElement.loading = loading;
    imageElement.onerror = null;

    if (card.image === null)
    {
        imageElement.src = missingImage;
        imageElement.dataset.placeholder = "missing";
        return;
    }

    imageElement.dataset.placeholder = "";
    imageElement.onerror = () =>
    {
        imageElement.onerror = null;
        imageElement.src = brokenImage;
        imageElement.dataset.placeholder = "error";
    };

    imageElement.src = card.image;
}

export function setMetadataImage(imageElement, imageUrl, loading = "lazy")
{
    imageElement.alt = "";
    imageElement.loading = loading;
    imageElement.onerror = null;

    if (imageUrl == null)
    {
        imageElement.src = missingMetadataImage;
        imageElement.dataset.placeholder = "missing";
        return;
    }

    imageElement.dataset.placeholder = "";
    imageElement.onerror = () =>
    {
        imageElement.onerror = null;
        imageElement.src = brokenMetadataImage;
        imageElement.dataset.placeholder = "error";
    };

    imageElement.src = imageUrl;
}
