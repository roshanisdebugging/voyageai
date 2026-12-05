import React, { useState } from 'react';
import { useAuth } from '../../auth/AuthContext';
import { displayName, initials, ownPhoto } from '../../utils/identity';

/** The signed-in person: their own photo if they have one, otherwise their initials. Size and border come from the caller. */
export const UserAvatar: React.FC<{ className?: string }> = ({ className = '' }) => {
  const { userProfile, authUser } = useAuth();
  const [broken, setBroken] = useState<string | null>(null);
  const name = displayName(userProfile, authUser?.email);
  const photo = ownPhoto(userProfile?.avatarUrl);

  if (photo && broken !== photo) {
    return <img src={photo} alt={name} className={`rounded-full object-cover ${className}`} onError={() => setBroken(photo)} decoding="async" />;
  }
  return (
    <span role="img" aria-label={name} className={`grid place-items-center rounded-full bg-[#E8F0EE] dark:bg-emerald-950 font-extrabold text-[#355F58] dark:text-emerald-300 select-none ${className}`}>
      {initials(name)}
    </span>
  );
};
