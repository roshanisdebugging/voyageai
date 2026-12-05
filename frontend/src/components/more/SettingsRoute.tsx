import React from 'react';
import { Navigate } from 'react-router-dom';
import { DESKTOP_QUERY, useMediaQuery } from '../../hooks/useMediaQuery';
import { SavedPlacesPage } from '../places/SavedPlacesPage';
import { MorePage } from './MorePage';
import { SettingsDesktop } from './desktop/SettingsDesktop';
import { sectionPath } from './desktop/settingsModel';

/** "/more" and "/more/<section>": the desktop Settings page, or the phone's More page as before. */
export const SettingsRoute: React.FC = () => (useMediaQuery(DESKTOP_QUERY) ? <SettingsDesktop /> : <MorePage />);

/** "/saved-places" is a Settings section on desktop, and its own page on phones. */
export const SavedPlacesRoute: React.FC = () => (useMediaQuery(DESKTOP_QUERY) ? <Navigate to={sectionPath('saved')} replace /> : <SavedPlacesPage />);
