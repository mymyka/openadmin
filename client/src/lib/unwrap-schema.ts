// SPDX-FileCopyrightText: 2026 OpenAdmin
//
// SPDX-License-Identifier: AGPL-3.0-or-later

import type { JsonSchema } from "@/schemas/json-schema"

/** Follows `$ref` and unwraps `T | null` down to the schema of `T`. */
export function unwrapSchema(
	schema: JsonSchema | undefined,
	root: JsonSchema,
): JsonSchema | undefined {
	if (schema?.$ref) {
		const key = schema.$ref.split("/").pop() ?? ""
		const target = root.$defs?.[key] ?? root.definitions?.[key]
		return target ? unwrapSchema(target, root) : schema
	}
	const options = schema?.anyOf?.filter((option) => option.type !== "null")
	// A union of several real types has no single schema to unwrap to.
	return options?.length === 1 ? unwrapSchema(options[0], root) : schema
}
