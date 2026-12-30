<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, watchEffect } from "vue"
import type { FieldDef } from "@/components/form/field"
import { useReference } from "@/composables/openadmin-reference"
import { activePicker, referenceLabels, usePickerRoute } from "@/composables/reference-picker"
import { toFieldValue } from "@/lib/reference-field"
import type { Color } from "@/schemas/color"
import type { Icon } from "@/schemas/icon"
import ReferenceTable from "./ReferenceTable.vue"

// Rendered by the form or action that owns the field rather than by the field
// itself, which an action's dialog unmounts while the table is on screen.
const props = defineProps<{
	owner: { name: string; icon?: Icon | null; color?: Color | null }
	componentId: string
	def: FieldDef
	value: unknown
}>()

const emit = defineEmits<{ pick: [value: unknown] }>()

const reference = computed(() => props.def.reference!)

const { close } = usePickerRoute(() => props.componentId)

const { component, sectionId, pageId, isLoading } = useReference({
	componentId: () => reference.value.tableId,
})

const table = computed(() => (component.value?.type === "table" ? component.value : null))

const selected = computed(() =>
	[props.value]
		.flat()
		.filter((item) => item !== undefined && item !== null && item !== "")
		.map(String),
)

const labelKey = (value: string) => `${reference.value.tableId}:${value}`

const labels = computed(() =>
	Object.fromEntries(
		selected.value.map((value) => [value, referenceLabels[labelKey(value)] ?? value]),
	),
)

const onConfirm = (values: string[], picked: Record<string, string>) => {
	for (const value of values) referenceLabels[labelKey(value)] = picked[value] ?? value
	emit("pick", toFieldValue(reference.value, values))
	close()
}

watchEffect(() => {
	activePicker.value = {
		owner: props.owner,
		field: { name: props.def.label, icon: props.def.icon, color: props.def.color },
		close,
	}
})

// The table opens at the top, and closing it returns to where the field was.
const scrolled = window.scrollY
onMounted(() => window.scrollTo(0, 0))
onUnmounted(async () => {
	activePicker.value = null
	await nextTick()
	window.scrollTo(0, scrolled)
})
</script>

<template>
	<Teleport defer to="#reference-picker">
		<ReferenceTable
			v-if="table && sectionId && pageId"
			:section-id="sectionId"
			:page-id="pageId"
			:table-id="table.id"
			:reference="reference"
			:selected="selected"
			:labels="labels"
			@confirm="onConfirm"
			@cancel="close"
		/>
		<p v-else-if="!isLoading" class="text-muted-foreground text-sm">
			The referenced table is not available.
		</p>
	</Teleport>
</template>
