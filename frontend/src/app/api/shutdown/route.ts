import { NextResponse } from "next/server";

export async function POST() {
  // Responde antes de matar o processo para o cliente receber o 200
  setTimeout(() => process.exit(0), 300);
  return NextResponse.json({ ok: true });
}
