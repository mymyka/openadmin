// SPDX-FileCopyrightText: 2026 OpenAdmin
//
// SPDX-License-Identifier: AGPL-3.0-or-later

const SAFE_PROTOCOLS = new Set(["http:", "https:", "blob:", "data:"])

function clickDownloadLink(href: string, filename: string): void {
	const anchor = document.createElement("a")
	anchor.href = href
	anchor.download = filename
	// `download` is ignored for cross-origin links, which would otherwise
	// navigate away from the panel.
	anchor.target = "_blank"
	anchor.rel = "noopener noreferrer"
	document.body.append(anchor)
	anchor.click()
	anchor.remove()
}

export function downloadLink(link: string, filename: string): void {
	const url = new URL(link, window.location.href)
	if (!SAFE_PROTOCOLS.has(url.protocol)) throw new Error(`Unsupported file link: ${url.protocol}`)
	clickDownloadLink(url.href, filename)
}

export function downloadBlob(blob: Blob, filename: string): void {
	const url = URL.createObjectURL(blob)
	clickDownloadLink(url, filename)
	// Revoking right away can cancel the download before the browser reads it.
	setTimeout(() => URL.revokeObjectURL(url), 60_000)
}

/** Whether a successful response is a file rather than a JSON action result. */
export function isFileResponse(response: Response): boolean {
	if (response.status === 204) return false
	if (response.headers.has("Content-Disposition")) return true
	const type = response.headers.get("Content-Type")
	return type !== null && !type.startsWith("application/json")
}

export function filenameOfResponse(response: Response): string | undefined {
	const disposition = response.headers.get("Content-Disposition")
	if (!disposition) return undefined

	// Non-ASCII names arrive percent-encoded as `filename*=utf-8''...`.
	const encoded = disposition.match(/filename\*\s*=\s*utf-8''([^;]+)/i)?.[1]
	if (encoded) return decodeURIComponent(encoded)

	return disposition
		.match(/filename\s*=\s*(?:"([^"]*)"|([^;]+))/i)
		?.slice(1)
		.find(Boolean)
}
