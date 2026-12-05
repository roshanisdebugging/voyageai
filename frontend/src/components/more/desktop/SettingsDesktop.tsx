import React, { useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Bookmark, CircleHelp, Languages, LogOut, SlidersHorizontal, SunMoon, UserRound } from 'lucide-react';
import { useAuth } from '../../../auth/AuthContext';
import { useDialogKeys } from '../../../hooks/useDialogKeys';
import { Portal } from '../../common/Portal';
import { SECTIONS, sectionFrom, sectionPath, type SectionId } from './settingsModel';
import { ProfileSection } from './ProfileSection';
import { PreferencesSection } from './PreferencesSection';
import { SavedSection } from './SavedSection';
import { AppearanceSection, HelpSection, VoiceSection } from './OtherSections';
import '../../../styles/desktop-settings.css';

const ICONS: Record<SectionId, React.ElementType> = {
  profile: UserRound, preferences: SlidersHorizontal, saved: Bookmark, appearance: SunMoon, voice: Languages, help: CircleHelp,
};

const PANES: Record<SectionId, React.FC> = {
  profile: ProfileSection, preferences: PreferencesSection, saved: SavedSection,
  appearance: AppearanceSection, voice: VoiceSection, help: HelpSection,
};

const SignOut: React.FC<{ onClose: () => void }> = ({ onClose }) => {
  const { signOut } = useAuth();
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  const dialog = useRef<HTMLDivElement>(null);
  useDialogKeys(true, onClose, dialog);
  const leave = async () => {
    setBusy(true);
    await signOut();
    navigate('/login');
  };
  return (
    <Portal>
      <div className="d-set-veil" onClick={onClose}>
        <div ref={dialog} role="alertdialog" aria-modal="true" aria-labelledby="sign-out-title" aria-describedby="sign-out-text" className="d-set-dialog" onClick={(e) => e.stopPropagation()}>
          <h2 id="sign-out-title">Sign out of Cruiser?</h2>
          <p id="sign-out-text">You’ll need your email and password to sign in again.</p>
          <div>
            <button type="button" className="d-btn d-btn-plain" onClick={onClose} disabled={busy}>Cancel</button>
            <button type="button" className="d-btn d-set-danger" onClick={() => void leave()} disabled={busy}>{busy ? 'Signing out…' : 'Sign out'}</button>
          </div>
        </div>
      </div>
    </Portal>
  );
};

/** Desktop Settings: the sections on the left, the chosen one on the right. Each section has its own address. */
export const SettingsDesktop: React.FC = () => {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const section = sectionFrom(pathname);
  const [leaving, setLeaving] = useState(false);
  const Pane = PANES[section];
  const title = SECTIONS.find((s) => s.id === section)!.label;

  return (
    <div className="d-set-page">
    <div className="d-set">
      <nav className="d-set-nav" aria-label="Settings sections">
        <h1>Settings</h1>
        <ul>
          {SECTIONS.map(({ id, label }) => {
            const Icon = ICONS[id];
            return (
              <li key={id}>
                <button type="button" aria-current={section === id ? 'page' : undefined} onClick={() => navigate(sectionPath(id))}>
                  <Icon className="size-4" aria-hidden="true" /> {label}
                </button>
              </li>
            );
          })}
        </ul>
        <button type="button" className="d-set-leave" onClick={() => setLeaving(true)}><LogOut className="size-4" aria-hidden="true" /> Sign out</button>
        <p className="d-set-version">Version {__APP_VERSION__}</p>
      </nav>
      <section key={section} className="d-set-pane" aria-labelledby="settings-pane-title">
        <h2 id="settings-pane-title">{title}</h2>
        {/* Saved places are cards already; the other sections sit on one sheet. */}
        {section === 'saved' ? <Pane /> : <div className="d-set-sheet"><Pane /></div>}
      </section>
      {leaving && <SignOut onClose={() => setLeaving(false)} />}
    </div>
    </div>
  );
};
