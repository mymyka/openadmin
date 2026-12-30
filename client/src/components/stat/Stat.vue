<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { useColor } from "@/composables/colors"
import {
	Card,
	CardAction,
	CardDescription,
	CardFooter,
	CardHeader,
	CardTitle,
} from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { Spinner } from "@/components/ui/spinner"
import { Icon } from "@iconify/vue"
import { useStat } from "@/composables/openadmin-stat"
import { computed } from "vue"

const props = defineProps<{
	sectionId: string
	pageId: string
	statId: string
}>()
const { stat, data, value, isLoading, isFetching } = useStat({
	sectionId: props.sectionId,
	pageId: props.pageId,
	statId: props.statId,
})
// a StatResponse may override the icon and color declared in the spec
const override = computed(() => (typeof data.value === "object" ? data.value : null))
const icon = computed(() => override.value?.icon ?? stat.value?.icon)
const { style } = useColor(() => override.value?.color ?? stat.value?.color ?? "slate")
</script>

<template>
	<Card class="min-w-0 flex-1 basis-40 gap-1 py-3">
		<template v-if="stat">
			<CardHeader class="gap-1 px-4">
				<CardAction v-if="isFetching">
					<Spinner class="text-muted-foreground/40 size-3" />
				</CardAction>
				<CardDescription class="flex min-w-0 items-center gap-1.5 text-xs">
					<Icon
						v-if="icon"
						:icon="`lucide:${icon}`"
						:class="style.text"
						class="size-3.5 shrink-0"
					/>
					<span class="truncate" :title="stat.name">{{ stat.name }}</span>
				</CardDescription>
				<CardTitle class="min-w-0 truncate text-2xl leading-8 tabular-nums">
					<Skeleton v-if="isLoading" class="h-8 w-16" />
					<template v-else>{{ value ?? "—" }}</template>
				</CardTitle>
			</CardHeader>
			<CardFooter v-if="stat.description" class="px-4">
				<p class="text-muted-foreground min-w-0 truncate text-xs" :title="stat.description">
					{{ stat.description }}
				</p>
			</CardFooter>
		</template>
		<CardHeader v-else class="gap-1 px-4">
			<Skeleton class="h-4 w-24" />
			<Skeleton class="h-8 w-16" />
		</CardHeader>
	</Card>
</template>
