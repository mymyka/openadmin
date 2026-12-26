<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { useRoute } from "vue-router"
import AppSidebar from "@/components/dashboard/Sidebar.vue"
import TopPanel from "@/components/dashboard/TopPanel.vue"
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar"
import { activePicker } from "@/composables/reference-picker"

const route = useRoute()
</script>

<template>
	<SidebarProvider>
		<AppSidebar />
		<SidebarInset>
			<TopPanel />
			<!-- Not a scroll container while picking, so the picker's footer can stick to the window. -->
			<main class="min-w-0 flex-1 p-4 md:p-6" :class="{ 'overflow-auto': !activePicker }">
				<div id="reference-picker" />
				<!-- Hidden rather than unmounted, so a half-filled form keeps its values. -->
				<div v-show="!activePicker" class="h-full">
					<router-view :key="route.path" />
				</div>
			</main>
		</SidebarInset>
	</SidebarProvider>
</template>
