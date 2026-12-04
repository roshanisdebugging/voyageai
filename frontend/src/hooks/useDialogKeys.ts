import { useEffect, useRef, useState, type RefObject } from 'react';
import { DESKTOP_QUERY } from './useMediaQuery';

const FOCUSABLE = 'button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
/** Open dialogs, oldest first: Escape closes only the top one. */
const openDialogs: object[] = [];

/**
 * Desktop keyboard behaviour for a dialog: focus moves into it, Escape closes it, and focus returns to the button
 * that opened it. Does nothing below the desktop breakpoint. `escape: false` for a dialog that handles Escape itself.
 */
export function useDialogKeys(
  isOpen: boolean,
  onClose: () => void,
  dialogRef: RefObject<HTMLElement | null>,
  { escape = true }: { escape?: boolean } = {},
) {
  // Read while rendering the opening: an autoFocus field inside the dialog takes focus before any effect runs.
  const [seen, setSeen] = useState(() => ({ open: isOpen, opener: isOpen ? document.activeElement : null }));
  if (seen.open !== isOpen) setSeen({ open: isOpen, opener: isOpen ? document.activeElement : seen.opener });
  const opener = seen.opener;

  const close = useRef(onClose);
  useEffect(() => { close.current = onClose; });

  useEffect(() => {
    if (!isOpen || !window.matchMedia(DESKTOP_QUERY).matches) return;
    const token = {};
    openDialogs.push(token);
    const dialog = dialogRef.current;
    if (dialog && !dialog.contains(document.activeElement)) {
      dialog.querySelector<HTMLElement>(FOCUSABLE)?.focus({ preventScroll: true });
    }
    const onKey = (event: KeyboardEvent) => {
      if (!escape || event.key !== 'Escape' || event.defaultPrevented || openDialogs.at(-1) !== token) return;
      event.preventDefault();
      close.current();
    };
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('keydown', onKey);
      openDialogs.splice(openDialogs.indexOf(token), 1);
      const target = opener;
      const focused = document.activeElement;
      const focusIsLoose = !focused || focused === document.body || Boolean(dialog?.contains(focused));
      if (focusIsLoose && target instanceof HTMLElement && target.isConnected) target.focus({ preventScroll: true });
    };
  }, [isOpen, escape, dialogRef, opener]);
}
