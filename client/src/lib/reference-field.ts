// SPDX-FileCopyrightText: 2026 OpenAdmin
//
// SPDX-License-Identifier: AGPL-3.0-or-later

import { unwrapSchema } from "@/lib/unwrap-schema"
import type { FieldConfig } from "@/schemas/field-config"
import type { JsonSchema } from "@/schemas/json-schema"

/** A field whose value is picked from the rows of another table. */
export interface ReferenceDef {
	tableId: string
	/** Row column whose value ends up in the field. */
	valueKey: string
	multiple: boolean
	numeric: boolean
}

export function referenceOf(
	property: JsonSchema,
	root: JsonSchema,
	config: FieldConfig | undefined,
): ReferenceDef | undefined {
	if (!config?.reference) return undefined
	const schema = unwrapSchema(property, root)
	const multiple = schema?.type === "array"
	const items = Array.isArray(schema?.items) ? schema.items[0] : schema?.items
	const item = multiple ? unwrapSchema(items, root) : schema

	return {
		tableId: config.reference,
		valueKey: config.reference_field ?? "id",
		multiple,
		numeric: item?.type === "integer" || item?.type === "number",
	}
}

/** Picked record values, shaped the way the field expects them. */
export function toFieldValue(reference: ReferenceDef, values: string[]) {
	const typed = values.map((value) => (reference.numeric ? Number(value) : value))
	return reference.multiple && typed.length ? typed : typed[0]
}
