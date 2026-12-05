import React, { useState } from 'react';
import { BadgeCheck } from 'lucide-react';
import { useAuth } from '../../../auth/AuthContext';
import { Row } from './Row';
import { displayName, initials, memberSince, ownPhoto } from './settingsModel';

const NameForm: React.FC<{ onDone: () => void }> = ({ onDone }) => {
  const { userProfile, updateOnboarding } = useAuth();
  const [first, setFirst] = useState(userProfile?.firstName || '');
  const [last, setLast] = useState(userProfile?.lastName || '');
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!first.trim()) return;
    setBusy(true);
    setFailed(false);
    try {
      await updateOnboarding({ firstName: first.trim(), lastName: last.trim() });
      onDone();
    } catch (err) {
      console.warn('[SETTINGS] name not saved', err);
      setFailed(true);
      setBusy(false);
    }
  };
  return (
    <form className="d-set-form" onSubmit={save} onKeyDown={(e) => { if (e.key === 'Escape') onDone(); }}>
      <label>First name<input value={first} onChange={(e) => setFirst(e.target.value)} required maxLength={60} autoFocus autoComplete="given-name" /></label>
      <label>Last name<input value={last} onChange={(e) => setLast(e.target.value)} maxLength={60} autoComplete="family-name" /></label>
      <div className="d-set-form-actions">
        <button type="submit" className="d-btn d-btn-primary" disabled={busy || !first.trim()}>{busy ? 'Saving…' : 'Save'}</button>
        <button type="button" className="d-btn d-btn-plain" onClick={onDone} disabled={busy}>Cancel</button>
      </div>
      {failed && <p className="d-set-error" role="alert">Couldn’t save your name. Please try again.</p>}
    </form>
  );
};

export const ProfileSection: React.FC = () => {
  const { userProfile, authUser } = useAuth();
  const [editing, setEditing] = useState(false);
  const [broken, setBroken] = useState(false);
  const name = displayName(userProfile, authUser?.email);
  const photo = broken ? null : ownPhoto(userProfile?.avatarUrl);
  const since = memberSince(authUser?.createdAt);

  return (
    <>
      <div className="d-set-who">
        {photo ? <img src={photo} alt="" onError={() => setBroken(true)} /> : <span aria-hidden="true">{initials(name)}</span>}
        <div>
          <p className="d-set-name">{name}</p>
          {authUser?.email && (
            <p className="d-set-mail">
              <span>{authUser.email}</span>
              {authUser.emailVerified && <span className="d-set-verified"><BadgeCheck className="size-3.5" aria-hidden="true" /> Verified</span>}
            </p>
          )}
        </div>
        {!editing && <button type="button" className="d-btn d-btn-plain" onClick={() => setEditing(true)}>Edit</button>}
      </div>

      {(editing || authUser?.phone || since) && (
        <div className="d-set-rows">
          {editing && <Row label="Name" description="Shown on your profile." stacked><NameForm onDone={() => setEditing(false)} /></Row>}
          {authUser?.phone && <Row label="Phone"><span className="d-set-value">{authUser.phone}</span></Row>}
          {since && <Row label="Member since"><span className="d-set-value">{since}</span></Row>}
        </div>
      )}
    </>
  );
};
