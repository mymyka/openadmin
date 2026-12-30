// SPDX-FileCopyrightText: 2026 OpenAdmin
//
// SPDX-License-Identifier: AGPL-3.0-or-later

import { computed, reactive, shallowRef } from "vue"
import { useRoute, useRouter } from "vue-router"
import type { Color } from "@/schemas/color"
import type { Icon } from "@/schemas/icon"

interface Crumb {
	name: string
	icon?: Icon | null
	color?: Color | null
}

export interface ActivePicker {
	/** The form or action being filled in. */
	owner: Crumb
	field: Crumb
	close: () => void
}

/** The picker on screen, if any: the layout and the breadcrumbs follow it. */
export const activePicker = shallowRef<ActivePicker | null>(null)

/** Display labels of picked records, keyed by `${tableId}:${value}`. */
export const referenceLabels = reactive<Record<string, string>>({})

/**
 * Which field is being picked for is kept in the URL, so the browser's back
 * button closes the picker.
 */
export const usePickerRoute = (componentId: () => string) => {
	const route = useRoute()
	const router = useRouter()

	const pickedKey = computed(() => {
		const prefix = `${componentId()}.`
		const pick = String(route.query.pick ?? "")
		return pick.startsWith(prefix) ? pick.slice(prefix.length) : null
	})

	const open = (key: string) =>
		router.push({
			query: { ...route.query, pick: `${componentId()}.${key}` },
			state: { picker: true },
		})

	const close = () => {
		if (window.history.state?.picker) router.back()
		else router.replace({ query: { ...route.query, pick: undefined } })
	}

	return { pickedKey, open, close }
}
