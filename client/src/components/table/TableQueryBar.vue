<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import {
	ArrowDownIcon,
	ArrowDownUpIcon,
	ArrowUpIcon,
	ListFilterIcon,
	PlusIcon,
	XIcon,
} from "@lucide/vue"
import type { SortingState } from "@tanstack/vue-table"
import { computed } from "vue"
import { Button } from "@/components/ui/button"
import {
	DropdownMenu,
	DropdownMenuContent,
	DropdownMenuItem,
	DropdownMenuRadioGroup,
	DropdownMenuRadioItem,
	DropdownMenuShortcut,
	DropdownMenuSub,
	DropdownMenuSubContent,
	DropdownMenuSubTrigger,
	DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

const props = defineProps<{
	/** Columns the backend can sort by. */
	options: { id: string; label: string }[]
}>()

/** Shared with the table, so clicking a column header and using this bar edit the same sorts. */
const sorting = defineModel<SortingState>("sorting", { required: true })

const labelOf = (id: string) => props.options.find((option) => option.id === id)?.label ?? id

// Columns that aren't sorted yet. Already-sorted ones are edited through their chip instead.
const availableOptions = computed(() =>
	props.options.filter((option) => !sorting.value.some((sort) => sort.id === option.id)),
)

const addSort = (id: string, desc: boolean) => {
	sorting.value = [...sorting.value.filter((sort) => sort.id !== id), { id, desc }]
}

const setDirection = (id: string, desc: boolean) => {
	sorting.value = sorting.value.map((sort) => (sort.id === id ? { ...sort, desc } : sort))
}

const removeSort = (id: string) => {
	sorting.value = sorting.value.filter((sort) => sort.id !== id)
}
</script>

<template>
	<div
		v-for="sort in sorting"
		:key="sort.id"
		class="bg-background dark:bg-input/30 dark:border-input flex h-9 items-center rounded-md border text-sm shadow-xs"
	>
		<DropdownMenu>
			<DropdownMenuTrigger as-child>
				<button
					type="button"
					class="hover:bg-accent focus-visible:ring-ring/50 flex h-full items-center gap-1.5 rounded-l-md pr-2 pl-3 outline-none focus-visible:ring-3"
				>
					<span class="text-muted-foreground">Sort</span>
					<span class="font-medium">{{ labelOf(sort.id) }}</span>
					<ArrowDownIcon v-if="sort.desc" class="text-muted-foreground size-3.5" />
					<ArrowUpIcon v-else class="text-muted-foreground size-3.5" />
				</button>
			</DropdownMenuTrigger>
			<DropdownMenuContent align="start">
				<DropdownMenuRadioGroup
					:model-value="sort.desc ? 'desc' : 'asc'"
					@update:model-value="(value) => setDirection(sort.id, value === 'desc')"
				>
					<DropdownMenuRadioItem value="asc">
						<ArrowUpIcon />
						Ascending
					</DropdownMenuRadioItem>
					<DropdownMenuRadioItem value="desc">
						<ArrowDownIcon />
						Descending
					</DropdownMenuRadioItem>
				</DropdownMenuRadioGroup>
			</DropdownMenuContent>
		</DropdownMenu>

		<button
			type="button"
			:aria-label="`Remove sort by ${labelOf(sort.id)}`"
			class="text-muted-foreground hover:bg-accent hover:text-accent-foreground focus-visible:ring-ring/50 flex h-full items-center rounded-r-md px-2 outline-none focus-visible:ring-3"
			@click="removeSort(sort.id)"
		>
			<XIcon class="size-3.5" />
		</button>
	</div>

	<DropdownMenu>
		<DropdownMenuTrigger as-child>
			<Button variant="outline" aria-label="Add sort or filter">
				<PlusIcon />
			</Button>
		</DropdownMenuTrigger>
		<DropdownMenuContent align="start" class="w-48">
			<!-- Each step is a submenu, so the menus open next to each other and stay open. -->
			<DropdownMenuSub>
				<DropdownMenuSubTrigger :disabled="availableOptions.length === 0">
					<ArrowDownUpIcon />
					Sort
				</DropdownMenuSubTrigger>
				<DropdownMenuSubContent
					class="max-h-(--reka-dropdown-menu-content-available-height) w-48 overflow-y-auto"
				>
					<DropdownMenuSub v-for="option in availableOptions" :key="option.id">
						<DropdownMenuSubTrigger>{{ option.label }}</DropdownMenuSubTrigger>
						<DropdownMenuSubContent class="w-40">
							<DropdownMenuItem @select="addSort(option.id, false)">
								<ArrowUpIcon />
								Ascending
							</DropdownMenuItem>
							<DropdownMenuItem @select="addSort(option.id, true)">
								<ArrowDownIcon />
								Descending
							</DropdownMenuItem>
						</DropdownMenuSubContent>
					</DropdownMenuSub>
				</DropdownMenuSubContent>
			</DropdownMenuSub>

			<DropdownMenuItem disabled>
				<ListFilterIcon />
				Filter
				<DropdownMenuShortcut>Soon</DropdownMenuShortcut>
			</DropdownMenuItem>
		</DropdownMenuContent>
	</DropdownMenu>
</template>
