import React, { useState } from 'react';
import { resolveImageUrl } from '../../../utils/imageUtils';
import { pickImageSrc } from '../../../utils/imageSources';

/** The photo behind a card; without one (or if it fails) the green gradient with the name's initial. */
export const Photo: React.FC<{ url?: string | null; name: string; eager?: boolean }> = ({ url, name, eager }) => {
  const resolved = resolveImageUrl(url);
  const [failed, setFailed] = useState<string | null>(null);
  const src = pickImageSrc(resolved, failed);
  if (!src) {
    return <div className="d-ex-photo d-ex-blank" aria-hidden="true"><span>{name.trim().charAt(0).toUpperCase()}</span></div>;
  }
  return <img className="d-ex-photo" src={src} alt="" loading={eager ? 'eager' : 'lazy'} decoding="async" onError={() => setFailed(src)} />;
};
