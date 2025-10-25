// utils/array.ts
export function uniqueDefinedStrings(arr: (string | undefined)[]): string[] {
  return Array.from(new Set(arr.filter((v): v is string => Boolean(v))))
}
