// SPDX-FileCopyrightText: 2026 OpenAdmin
//
// SPDX-License-Identifier: AGPL-3.0-or-later

import { z } from "zod"

export const profileSchema = z.object({
	username: z.string().nullable().optional(),
	avatar: z.string().nullable().optional(),
})

export type Profile = z.infer<typeof profileSchema>
