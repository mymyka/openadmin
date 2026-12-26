// SPDX-FileCopyrightText: 2026 OpenAdmin
//
// SPDX-License-Identifier: AGPL-3.0-or-later

import { z } from "zod"
import { colorSchema } from "./color"
import { iconSchema } from "./icon"

export const FIELD_STYLES = ["rich-text"] as const

export const fieldStyleSchema = z.enum(FIELD_STYLES)

export type FieldStyle = z.infer<typeof fieldStyleSchema>

export const fieldConfigSchema = z.object({
	reference: z.string().nullable().optional(),
	reference_field: z.string().optional(),
	icon: iconSchema.optional(),
	color: colorSchema.optional(),
	style: fieldStyleSchema.optional(),
})

export type FieldConfig = z.infer<typeof fieldConfigSchema>
