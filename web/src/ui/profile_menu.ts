import {
  backupToDriveAppData,
  isGoogleSignedIn,
  restoreFromDriveAppData,
  signInWithGoogle,
  signOutGoogle,
} from '../engine/storage/google_drive_sync';

const CLIENT_ID_KEY = 'absurd_google_client_id';

export function renderProfileAvatarHtml(): string {
  const signedIn = isGoogleSignedIn();
  return `
    <div class="profile-menu-wrap" id="profile-menu-wrap">
      <button type="button" class="profile-avatar-btn ${signedIn ? 'is-signed-in' : ''}" id="profile-avatar-btn" aria-expanded="false" aria-label="User Profile &amp; Sign In" title="Account &amp; Google Sync">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
          <circle cx="12" cy="7" r="4"/>
        </svg>
      </button>
      <div class="profile-popover" id="profile-popover" hidden>
        <div class="profile-popover__head">
          <strong>${signedIn ? 'Google Drive Connected' : 'Guest · Local Only'}</strong>
          <span class="pill">${signedIn ? 'appDataFolder' : 'IndexedDB'}</span>
        </div>
        <div class="profile-popover__actions" style="display:flex;gap:6px;padding:8px 12px 0;">
          <button type="button" class="btn" data-action="open-drawer" style="flex:1;">Settings &amp; Tools</button>
          <button type="button" class="btn" data-action="toggle-theme" style="flex:1;">Theme</button>
        </div>
        <div class="profile-popover__section">
          <label for="profile-client-id">Google OAuth Client ID</label>
          <input id="profile-client-id" type="text" placeholder="123456-abc.apps.googleusercontent.com" value="${localStorage.getItem(CLIENT_ID_KEY) ?? ''}" />
          ${
            signedIn
              ? `<div class="profile-popover__actions">
                   <button type="button" class="btn btn--primary" id="btn-drive-backup">Backup to Drive</button>
                   <button type="button" class="btn" id="btn-drive-restore">Restore</button>
                   <button type="button" class="btn" id="btn-google-signout">Sign Out</button>
                 </div>`
              : `<button type="button" class="btn btn--primary" id="btn-google-signin">Sign in with Google</button>`
          }
          <p class="profile-popover__status" id="profile-status" hidden></p>
        </div>
      </div>
    </div>
  `;
}

export function bindProfileMenu(onToast: (msg: string) => void, onRefresh: () => void): void {
  const btn = document.getElementById('profile-avatar-btn');
  const pop = document.getElementById('profile-popover');
  const statusEl = document.getElementById('profile-status');
  if (!btn || !pop) return;

  const setStatus = (msg: string) => {
    if (!statusEl) return;
    statusEl.textContent = msg;
    statusEl.hidden = !msg;
  };

  btn.addEventListener('click', (e) => {
    e.stopPropagation();
    const open = pop.hidden;
    pop.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
  });

  document.addEventListener('click', (e) => {
    if (!pop.hidden && !document.getElementById('profile-menu-wrap')?.contains(e.target as Node)) {
      pop.hidden = true;
      btn.setAttribute('aria-expanded', 'false');
    }
  });

  document.getElementById('btn-google-signin')?.addEventListener('click', async () => {
    const input = document.getElementById('profile-client-id') as HTMLInputElement | null;
    const clientId = input?.value.trim() ?? '';
    if (!clientId) {
      setStatus('Paste your Google OAuth Client ID first.');
      return;
    }
    localStorage.setItem(CLIENT_ID_KEY, clientId);
    setStatus('Opening Google Sign-In...');
    try {
      await signInWithGoogle(clientId);
      onToast('Signed in with Google');
      onRefresh();
    } catch (err) {
      setStatus(err instanceof Error ? err.message : 'Google Sign-In failed');
    }
  });

  document.getElementById('btn-drive-backup')?.addEventListener('click', async () => {
    setStatus('Backing up to Drive...');
    try {
      await backupToDriveAppData({ exportedAt: Date.now() });
      onToast('Backed up to Google Drive');
      setStatus('Backup complete.');
    } catch (err) {
      setStatus(err instanceof Error ? err.message : 'Backup failed');
    }
  });

  document.getElementById('btn-drive-restore')?.addEventListener('click', async () => {
    setStatus('Restoring from Drive...');
    try {
      const data = await restoreFromDriveAppData();
      onToast(data ? 'Restored from Google Drive' : 'No Drive backup found');
      setStatus(data ? 'Restore complete.' : 'No backup file in appDataFolder.');
    } catch (err) {
      setStatus(err instanceof Error ? err.message : 'Restore failed');
    }
  });

  document.getElementById('btn-google-signout')?.addEventListener('click', () => {
    signOutGoogle();
    onToast('Signed out');
    onRefresh();
  });
}
