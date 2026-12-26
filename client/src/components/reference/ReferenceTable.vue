<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { XIcon } from "@lucide/vue"
import type { RowSelectionState } from "@tanstack/vue-table"
import { computed, ref, watch } from "vue"
import DataTable from "@/components/table/DataTable.vue"
import TablePagination from "@/components/table/TablePagination.vue"
import TableQueryBar from "@/components/table/TableQueryBar.vue"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { isTableRow, useTable } from "@/composables/openadmin-table"
import type { ReferenceDef } from "@/lib/reference-field"
import type { TableRow } from "@/schemas/table"

const props = defineProps<{
	sectionId: string
	pageId: string
	tableId: string
	reference: ReferenceDef
	selected: string[]
	labels: Record<string, string>
}>()

const emit = defineEmits<{
	confirm: [values: string[], labels: Record<string, string>]
	cancel: []
}>()

const {
	columns,
	rows,
	error,
	isLoading,
	isPlaceholderData,
	hasSearch,
	searchQuery,
	hasSorting,
	sortOptions,
	sorting,
	hasPagination,
	pageIndex,
	perPage,
	total,
	hasPreviousPage,
	hasNextPage,
} = useTable({
	sectionId: props.sectionId,
	pageId: props.pageId,
	tableId: props.tableId,
})

const data = computed(() => (rows.value ?? []).filter(isTableRow))

// Row actions don't belong in a picker.
const pickerColumns = computed(() => columns.value.filter((column) => column.id !== "__actions__"))

const valueOf = (row: TableRow) => {
	const value = row[props.reference.valueKey]
	return value === undefined || value === null ? null : String(value)
}

// Keyed by record value rather than row position, so it holds across pages.
const selection = ref<RowSelectionState>(
	Object.fromEntries(props.selected.map((value) => [value, true])),
)

const selectedValues = computed(() =>
	Object.keys(selection.value).filter((value) => selection.value[value]),
)

const labels = ref({ ...props.labels })

watch(
	data,
	(page) => {
		for (const row of page) {
			const value = valueOf(row)
			if (value !== null) labels.value[value] = String(row.__view__ ?? value)
		}
	},
	{ immediate: true },
)

const missingValueKey = computed(
	() => data.value.length > 0 && data.value.every((row) => valueOf(row) === null),
)

const remove = (value: string) => {
	const { [value]: _, ...rest } = selection.value
	selection.value = rest
}

const confirm = () => emit("confirm", selectedValues.value, labels.value)
</script>

<template>
	<div class="container mx-auto space-y-4">
		<p v-if="error" role="alert" class="text-destructive text-sm">{{ error.message }}</p>
		<p v-if="missingValueKey" role="alert" class="text-destructive text-sm">
			This table has no "{{ props.reference.valueKey }}" column to select by.
		</p>

		<DataTable
			:columns="pickerColumns"
			:data="data"
			v-model:sorting="sorting"
			v-model:row-selection="selection"
			:get-row-id="(row, index) => valueOf(row) ?? `row-${index}`"
			:can-select-row="(row) => valueOf(row) !== null"
			:multi-select="props.reference.multiple"
			select-on-row-click
			hide-selection-count
			:manual-sorting="hasSorting"
			:manual-pagination="hasPagination"
			:page-size="perPage"
			:is-loading="isLoading"
			:is-placeholder-data="isPlaceholderData"
			:empty-message="pageIndex > 1 ? 'No rows left.' : 'No results.'"
		>
			<template v-if="hasSearch || hasSorting" #toolbar-start>
				<div class="flex min-w-0 flex-1 flex-wrap items-center gap-2">
					<Input v-if="hasSearch" v-model="searchQuery" class="max-w-sm" placeholder="Search..." />
					<TableQueryBar v-if="hasSorting" v-model:sorting="sorting" :options="sortOptions" />
				</div>
			</template>
		</DataTable>

		<TablePagination
			v-if="hasPagination"
			v-model:page="pageIndex"
			:per-page="perPage"
			:total="total"
			:has-previous-page="hasPreviousPage"
			:has-next-page="hasNextPage"
		/>

		<footer
			class="bg-background sticky bottom-0 z-10 flex flex-wrap items-center gap-3 border-t py-3"
		>
			<span class="text-sm font-medium tabular-nums">{{ selectedValues.length }} selected</span>
			<div class="flex max-h-20 min-w-0 flex-1 flex-wrap gap-1.5 overflow-y-auto">
				<Badge
					v-for="value in selectedValues"
					:key="value"
					variant="secondary"
					class="max-w-60 gap-1"
				>
					<span class="truncate">{{ labels[value] ?? value }}</span>
					<button
						type="button"
						:aria-label="`Remove ${labels[value] ?? value}`"
						class="hover:text-destructive"
						@click="remove(value)"
					>
						<XIcon class="size-3" />
					</button>
				</Badge>
			</div>
			<Button v-if="selectedValues.length" type="button" variant="ghost" @click="selection = {}">
				Clear
			</Button>
			<Button type="button" variant="outline" @click="emit('cancel')">Cancel</Button>
			<Button type="button" @click="confirm">Confirm</Button>
		</footer>
	</div>
</template>
