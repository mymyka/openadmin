<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { Table2Icon, XIcon } from "@lucide/vue"
import type { AnyFieldApi } from "@tanstack/vue-form"
import { computed } from "vue"
import FieldLabelText from "@/components/form/FieldLabelText.vue"
import { type FieldDef, isInvalid } from "@/components/form/field"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldLabel } from "@/components/ui/field"
import { referenceLabels, usePickerRoute } from "@/composables/reference-picker"
import { toFieldValue } from "@/lib/reference-field"

const props = defineProps<{
	field: AnyFieldApi
	def: FieldDef
	/** Id of the form or action the field belongs to. */
	componentId: string
}>()

const reference = computed(() => props.def.reference!)

const { open } = usePickerRoute(() => props.componentId)
const openPicker = () => open(props.def.key)

const labelOf = (value: string) => referenceLabels[`${reference.value.tableId}:${value}`] ?? value

const selected = computed(() => {
	const value = props.field.state.value
	const values = Array.isArray(value) ? value : [value]
	return values.filter((item) => item !== undefined && item !== null && item !== "").map(String)
})

const commit = (values: string[]) => {
	props.field.handleChange(toFieldValue(reference.value, values))
	props.field.handleBlur()
}
</script>

<template>
	<Field :data-invalid="isInvalid(props.field)">
		<FieldLabel :for="props.field.name">
			<FieldLabelText :def="props.def" />
		</FieldLabel>
		<div class="flex min-w-0 items-start gap-2">
			<div
				class="border-input dark:bg-input/30 flex min-h-9 min-w-0 flex-1 cursor-pointer flex-wrap items-center gap-1.5 rounded-md border px-2 py-1 text-sm"
				:class="{ 'border-destructive': isInvalid(props.field) }"
				@click="openPicker"
			>
				<Badge v-for="value in selected" :key="value" variant="secondary" class="max-w-full gap-1">
					<span class="truncate">{{ labelOf(value) }}</span>
					<button
						type="button"
						:aria-label="`Remove ${labelOf(value)}`"
						class="hover:text-destructive"
						@click.stop="commit(selected.filter((item) => item !== value))"
					>
						<XIcon class="size-3" />
					</button>
				</Badge>
				<span v-if="!selected.length" class="text-muted-foreground px-1">
					{{ reference.multiple ? "No records selected" : "No record selected" }}
				</span>
			</div>
			<Button :id="props.field.name" type="button" variant="outline" @click="openPicker">
				<Table2Icon data-icon="inline-start" />
				Browse
			</Button>
		</div>
		<FieldError v-if="isInvalid(props.field)" :errors="props.field.state.meta.errors" />
	</Field>
</template>
