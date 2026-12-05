
"use client";

import { useActionState } from "react";

import { copyStarterDeck } from "@/lib/actions/decks";

interface StarterCopyFormProps {
  starterKey: string;
  starterName: string;
  variant?: "primary" | "secondary";
}

export function StarterCopyForm({
  starterKey,
  starterName,
  variant = "secondary",
}: StarterCopyFormProps) {
  const [state, formAction, pending] = useActionState(
    copyStarterDeck.bind(null, starterKey),
    null,
  );

  const buttonClass =
    variant === "primary"
      ? "btn btn-primary min-h-12 w-full px-5 text-base"
      : "btn btn-secondary";

  return (
    <form action={formAction} className="space-y-2">
      <button
        type="submit"
        className={buttonClass}
        disabled={pending}
      >
        {pending
          ? "Adding..."
          : variant === "primary"
            ? `Copy ${starterName}`
            : `Add ${starterName}`}
      </button>

      {state && !state.ok && state.message && (
        <p role="alert" className="text-sm text-red-600">
          {state.message}
        </p>
      )}
    </form>
  );
}
