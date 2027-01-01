// SPDX-FileCopyrightText: 2026 OpenAdmin
//
// SPDX-License-Identifier: AGPL-3.0-or-later

import { useForm } from "@tanstack/vue-form"
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query"
import { toast } from "vue-sonner"
import { errorSchema } from "@/schemas/error"
import { type Login, loginSchema } from "@/schemas/login"
import { type Profile, profileSchema } from "@/schemas/profile"
import type { AppError } from "@/types/errors"

const PROFILE_QUERY_KEY = ["openadmin-profile"]

export const useProfile = () => {
	return useQuery<Profile, AppError>({
		queryKey: PROFILE_QUERY_KEY,
		retry: false,
		queryFn: async () => {
			const response = await fetch("auth/profile")
			const data = await response.json()

			if (!response.ok) {
				const error = errorSchema.parse(data)
				throw { ...error, status: response.status } satisfies AppError
			}

			return profileSchema.parse(data)
		},
	})
}

export const useLoginForm = ({ onSuccess }: { onSuccess?: () => void } = {}) => {
	const { mutate } = useLogin({ onSuccess })

	return useForm({
		defaultValues: {
			username: "",
			password: "",
		} satisfies Login,
		validators: {
			onChange: loginSchema,
		},
		onSubmit: async ({ value }) => {
			mutate(value)
		},
	})
}

export const useLogout = () => {
	const queryClient = useQueryClient()

	return useMutation({
		mutationFn: async () => {
			const response = await fetch("auth/logout", {
				method: "POST",
			})

			if (!response.ok) {
				const data = await response.json()
				const error = errorSchema.parse(data)
				toast.error(error.message)
				throw error
			}
		},
		onSuccess: () => {
			queryClient.removeQueries({ queryKey: PROFILE_QUERY_KEY })
			queryClient.invalidateQueries({ queryKey: ["openadmin-spec"] })
		},
	})
}

const useLogin = ({ onSuccess }: { onSuccess?: () => void } = {}) => {
	const queryClient = useQueryClient()

	return useMutation({
		mutationFn: async (body: Login) => {
			const response = await fetch("auth/login", {
				method: "POST",
				headers: { "Content-Type": "application/json" },
				body: JSON.stringify(body),
			})

			if (!response.ok) {
				const data = await response.json()
				const error = errorSchema.parse(data)
				toast.error(error.message)
				throw error
			}
		},
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: PROFILE_QUERY_KEY })
			queryClient.invalidateQueries({ queryKey: ["openadmin-spec"] })
			onSuccess?.()
		},
	})
}
