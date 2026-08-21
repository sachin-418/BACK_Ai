export type ImageResult = {
	session_id?: string
	prediction?: { class?: string; probability?: number; confidence?: string; [key: string]: unknown }
	class?: string
	probability?: number
	confidence?: string
	gradcam_url?: string | null
	disclaimer?: string
	recommendation?: string
}

export async function submitImage(image: File): Promise<ImageResult> {
	const formData = new FormData()
	formData.append('image', image)

	const response = await fetch('/api/v1/image', { method: 'POST', body: formData })
	if (!response.ok) throw new Error((await response.text()) || 'Image analysis failed')
	const data = await response.json()
	return data.prediction ? data : { ...data, prediction: data }
}
