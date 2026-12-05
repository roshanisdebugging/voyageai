import React, { useRef, useState } from 'react';
import { Check } from 'lucide-react';
import { useAuth } from '../../../auth/AuthContext';
import type { OnboardingUpdatePayload } from '../../../auth/types';
import { useToast } from '../../common/UndoToast';
import { Row } from './Row';
import { BUDGET_LEVELS, PREF_GROUPS, optionsFor, toggled } from './settingsModel';

/** Choices saved as they are tapped. Saves go one after another; a refused one puts the saved choice back. */
function useSavedChoices() {
  const { updateOnboarding } = useAuth();
  const { showToast } = useToast();
  const [draft, setDraft] = useState<OnboardingUpdatePayload>({});
  const [state, setState] = useState<'idle' | 'saving' | 'saved'>('idle');
  const queue = useRef<Promise<void>>(Promise.resolve());
  const pending = useRef(0);

  const save = (change: OnboardingUpdatePayload) => {
    setDraft((d) => ({ ...d, ...change }));
    setState('saving');
    pending.current += 1;
    queue.current = queue.current.then(async () => {
      let failed = false;
      try {
        await updateOnboarding(change);
      } catch (err) {
        console.warn('[SETTINGS] preference not saved', err);
        failed = true;
        showToast({ message: "Couldn't save that choice. Please try again.", tone: 'error' });
      }
      pending.current -= 1;
      if (pending.current === 0) {
        setDraft({});
        setState(failed ? 'idle' : 'saved');
      }
    });
  };
  return { draft, state, save };
}

export const PreferencesSection: React.FC = () => {
  const { userPreferences } = useAuth();
  const { draft, state, save } = useSavedChoices();
  const budget = draft.budgetLevel ?? userPreferences?.budgetLevel;
  const range = BUDGET_LEVELS.find((b) => b.id === budget)?.range;

  return (
    <>
      <p className="d-set-intro">
        <span>Choose any that fit. Changes are saved as you make them.</span>
        <span role="status">{state === 'saving' ? 'Saving…' : state === 'saved' ? 'Saved' : ''}</span>
      </p>
      <div className="d-set-rows">
        {PREF_GROUPS.map((group) => {
          const chosen: string[] = draft[group.field] ?? userPreferences?.[group.field] ?? [];
          return (
            <Row key={group.field} stacked id={`pref-${group.field}`} label={group.label} description={chosen.length ? group.description : `${group.description} Nothing chosen yet.`}>
              <div role="group" aria-labelledby={`pref-${group.field}`} className="d-set-chips">
                {optionsFor(group, chosen).map((o) => {
                  const on = chosen.includes(o.id);
                  return (
                    <button key={o.id} type="button" aria-pressed={on} onClick={() => save({ [group.field]: toggled(chosen, o.id) })}>
                      {on && <Check className="size-3.5" aria-hidden="true" />}{o.label}
                    </button>
                  );
                })}
              </div>
            </Row>
          );
        })}
        <Row id="pref-budget" stacked label="Budget" description={range ? `${range.charAt(0).toUpperCase()}${range.slice(1)}.` : 'Nothing chosen yet.'}>
          <div role="radiogroup" aria-labelledby="pref-budget" className="d-set-chips">
            {BUDGET_LEVELS.map((level) => (
              <button key={level.id} type="button" role="radio" aria-checked={budget === level.id} title={level.range}
                onClick={() => { if (budget !== level.id) save({ budgetLevel: level.id }); }}>
                {budget === level.id && <Check className="size-3.5" aria-hidden="true" />}{level.label}
              </button>
            ))}
          </div>
        </Row>
      </div>
    </>
  );
};
