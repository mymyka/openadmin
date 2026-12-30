<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { ChevronLeftIcon, ChevronRightIcon } from "@lucide/vue"
import { Button } from "@/components/ui/button"
import {
	Pagination,
	PaginationContent,
	PaginationEllipsis,
	PaginationFirst,
	PaginationItem,
	PaginationLast,
	PaginationNext,
	PaginationPrevious,
} from "@/components/ui/pagination"

const props = defineProps<{
	perPage: number
	/** `null` when the backend doesn't report one, leaving only previous and next. */
	total: number | null
	hasPreviousPage: boolean
	hasNextPage: boolean
}>()

const page = defineModel<number>("page", { required: true })
</script>

<template>
	<Pagination
		v-if="total !== null"
		v-model:page="page"
		:total="total"
		:items-per-page="props.perPage"
		:sibling-count="1"
		show-edges
	>
		<PaginationContent v-slot="{ items }">
			<PaginationFirst />
			<PaginationPrevious />

			<template v-for="(item, index) in items">
				<PaginationItem
					v-if="item.type === 'page'"
					:key="index"
					:value="item.value"
					:is-active="item.value === page"
				>
					{{ item.value }}
				</PaginationItem>
				<PaginationEllipsis v-else :key="item.type" :index="index" />
			</template>

			<PaginationNext />
			<PaginationLast />
		</PaginationContent>
	</Pagination>

	<div v-else class="flex items-center justify-center gap-1">
		<Button
			variant="ghost"
			class="gap-1 px-2.5 sm:pr-2.5"
			:disabled="!hasPreviousPage"
			@click="page--"
		>
			<ChevronLeftIcon data-icon="inline-start" />
			<span class="hidden sm:block">Previous</span>
		</Button>
		<Button variant="ghost" class="gap-1 px-2.5 sm:pr-2.5" :disabled="!hasNextPage" @click="page++">
			<span class="hidden sm:block">Next</span>
			<ChevronRightIcon data-icon="inline-end" />
		</Button>
	</div>
</template>
