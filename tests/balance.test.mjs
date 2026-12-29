import test from 'node:test';
import assert from 'node:assert/strict';
import { survey } from './bots.mjs';

// These pin the shape of the economy, not exact numbers.
test('careful and honest beats blind, and beats lying in the long run', () => {
  const careful = survey('careful', 40, 40), blind = survey('blind', 40, 40), liar = survey('liar', 40, 40);
  assert.ok(careful.end > blind.end * 1.4, `careful ${careful.end} blind ${blind.end}`);
  assert.ok(careful.end > liar.end * 1.5, `careful ${careful.end} liar ${liar.end}`);
  assert.ok(liar.worth7 > careful.worth7 * 0.9, 'lying should be tempting early');
  assert.ok(careful.broke < 0.3);
});
