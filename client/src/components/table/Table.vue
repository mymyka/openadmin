<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { computed } from "vue"
import { Input } from "@/components/ui/input"
import { isTableRow, useTable } from "@/composables/openadmin-table"
import DataTable from "./DataTable.vue"
import TablePagination from "./TablePagination.vue"
import TableQueryBar from "./TableQueryBar.vue"

const props = defineProps<{
	sectionId: string
	pageId: string
	tableId: string
}>()

const {
	columns,
	rows,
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

const emptyMessage = computed(() => (pageIndex.value > 1 ? "No rows left." : "No results."))
</script>

<template>
	<div class="container mx-auto space-y-4">
		<DataTable
			:columns="columns"
			:data="data"
			v-model:sorting="sorting"
			:manual-sorting="hasSorting"
			:manual-pagination="hasPagination"
			:page-size="perPage"
			:is-loading="isLoading"
			:is-placeholder-data="isPlaceholderData"
			:empty-message="emptyMessage"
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
	</div>
</template>
