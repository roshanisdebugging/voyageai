import { Component, type ErrorInfo, type ReactNode } from 'react';
import { MapPinOff, RefreshCw } from 'lucide-react';
import { mapsAuthFailed } from './googleMapsLoader';

/**
 * The last safety net around the map screen: whatever Google's script throws, only this screen says it can't show
 * the map. The rest of the app (navigation, trips) stays usable. Known failures (key refused, quota reached) are
 * handled inside MapView, which keeps the search and the list.
 */
export class MapBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('[MAP] the map screen failed:', error.name, info.componentStack?.split('\n')[1]?.trim() || '');
  }

  private retry = () => {
    // Google checks the key only when its script loads, so after a refusal a fresh page is the only real retry.
    if (mapsAuthFailed()) window.location.reload();
    else this.setState({ failed: false });
  };

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div className="flex-1 min-h-[350px] h-full flex items-center justify-center p-6" role="alert">
        <div className="max-w-xs text-center rounded-2xl bg-[var(--color-surface)] border border-[var(--color-border)] shadow-sm p-5 space-y-2">
          <MapPinOff className="w-6 h-6 mx-auto text-[color:var(--color-text-secondary)]" aria-hidden="true" />
          <p className="text-sm font-semibold text-[color:var(--color-text-primary)]">Map isn’t available right now</p>
          <button type="button" onClick={this.retry} className="min-h-[40px] px-4 rounded-full bg-[#355F58] text-white text-xs font-bold inline-flex items-center gap-1.5 press-scale">
            <RefreshCw className="w-3.5 h-3.5" aria-hidden="true" /> Retry
          </button>
        </div>
      </div>
    );
  }
}
