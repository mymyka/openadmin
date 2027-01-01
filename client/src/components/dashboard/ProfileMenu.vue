<!--
SPDX-FileCopyrightText: 2026 OpenAdmin

SPDX-License-Identifier: AGPL-3.0-or-later
-->

<script setup lang="ts">
import { ChevronsUpDownIcon, LogOutIcon } from "@lucide/vue"
import { computed } from "vue"
import { useRouter } from "vue-router"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import {
	DropdownMenu,
	DropdownMenuContent,
	DropdownMenuItem,
	DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { SidebarMenu, SidebarMenuButton, SidebarMenuItem } from "@/components/ui/sidebar"
import { useLogout, useProfile } from "@/composables/auth"

const router = useRouter()
const { data: profile } = useProfile()
const { mutate: logout } = useLogout()

const name = computed(() => profile.value?.username || "User")
const initials = computed(() => name.value.trim().slice(0, 2).toUpperCase())
const avatar = computed(
	() =>
		profile.value?.avatar ||
		`https://api.dicebear.com/9.x/shapes/svg?seed=${encodeURIComponent(name.value)}`,
)

function handleLogout() {
	logout(undefined, {
		onSuccess: () => router.push({ name: "login" }),
	})
}
</script>

<template>
	<SidebarMenu>
		<SidebarMenuItem>
			<DropdownMenu>
				<DropdownMenuTrigger as-child>
					<SidebarMenuButton
						size="lg"
						tooltip="Profile"
						class="data-[state=open]:bg-sidebar-accent data-[state=open]:text-sidebar-accent-foreground"
					>
						<Avatar class="size-8 rounded-lg">
							<AvatarImage :src="avatar" :alt="name" />
							<AvatarFallback class="rounded-lg">{{ initials }}</AvatarFallback>
						</Avatar>
						<span class="flex-1 truncate text-left font-medium">{{ name }}</span>
						<ChevronsUpDownIcon class="ml-auto" />
					</SidebarMenuButton>
				</DropdownMenuTrigger>
				<DropdownMenuContent
					class="w-(--reka-dropdown-menu-trigger-width) min-w-56 rounded-lg"
					align="start"
					side="top"
					:side-offset="4"
				>
					<DropdownMenuItem @select="handleLogout">
						<LogOutIcon />
						Logout
					</DropdownMenuItem>
				</DropdownMenuContent>
			</DropdownMenu>
		</SidebarMenuItem>
	</SidebarMenu>
</template>
