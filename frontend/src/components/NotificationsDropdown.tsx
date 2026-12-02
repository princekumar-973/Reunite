import React, { useState, useRef, useEffect } from 'react';
import {
  Bell,
  Check,
  CheckCheck,
  ExternalLink,
  Loader2,
  Package,
  RefreshCw,
  User as UserIcon,
} from 'lucide-react';
import { AppNotification } from '../types';

interface NotificationsDropdownProps {
  notifications: AppNotification[];
  unreadCount: number;
  loading: boolean;
  onRefresh: () => void;
  onMarkRead: (id: string) => Promise<void>;
  onMarkAllRead: () => Promise<void>;
  onViewClaim: (notification: AppNotification) => void;
}

export const NotificationsDropdown: React.FC<NotificationsDropdownProps> = ({
  notifications,
  unreadCount,
  loading,
  onRefresh,
  onMarkRead,
  onMarkAllRead,
  onViewClaim,
}) => {
  const [open, setOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const handleOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    if (open) {
      document.addEventListener('mousedown', handleOutside);
    }
    return () => document.removeEventListener('mousedown', handleOutside);
  }, [open]);

  const handleToggle = () => {
    const next = !open;
    setOpen(next);
    if (next) {
      onRefresh();
    }
  };

  return (
    <div className="relative" ref={containerRef}>
      <button
        type="button"
        onClick={handleToggle}
        aria-label="Notifications"
        className="relative p-2.5 rounded-xl bg-slate-900 border border-slate-700/80 hover:border-indigo-500/50 text-slate-300 hover:text-white transition-all cursor-pointer"
      >
        <Bell className="w-4 h-4" />
        {unreadCount > 0 && (
          <span className="absolute -top-1.5 -right-1.5 min-w-[18px] h-[18px] px-1 rounded-full bg-rose-500 text-white text-[10px] font-extrabold flex items-center justify-center shadow-md shadow-rose-500/40 border border-slate-950">
            {unreadCount > 99 ? '99+' : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-2xl glass-panel shadow-2xl border border-slate-700/80 z-50 overflow-hidden animate-in fade-in slide-in-from-top-2 duration-150">
          {/* Header */}
          <div className="px-4 py-3 border-b border-slate-800 bg-slate-900/90 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Bell className="w-4 h-4 text-indigo-400" />
              <span className="text-xs font-bold text-white">Notifications</span>
              {unreadCount > 0 && (
                <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30">
                  {unreadCount} unread
                </span>
              )}
            </div>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={onRefresh}
                title="Refresh notifications"
                className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors cursor-pointer"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin text-indigo-400' : ''}`} />
              </button>
              {unreadCount > 0 && (
                <button
                  type="button"
                  onClick={onMarkAllRead}
                  className="px-2 py-1 rounded-lg text-[10px] font-semibold text-indigo-300 hover:bg-indigo-500/15 flex items-center gap-1 transition-colors cursor-pointer"
                >
                  <CheckCheck className="w-3 h-3" />
                  Mark all read
                </button>
              )}
            </div>
          </div>

          {/* Notification List */}
          <div className="max-h-96 overflow-y-auto divide-y divide-slate-800/80">
            {loading && notifications.length === 0 ? (
              <div className="py-10 flex flex-col items-center justify-center text-slate-400 gap-2">
                <Loader2 className="w-5 h-5 animate-spin text-indigo-400" />
                <span className="text-xs">Loading notifications...</span>
              </div>
            ) : notifications.length === 0 ? (
              <div className="py-10 px-6 text-center space-y-2">
                <Bell className="w-7 h-7 text-slate-600 mx-auto" />
                <p className="text-xs font-semibold text-slate-300">No notifications yet</p>
                <p className="text-[11px] text-slate-500">
                  You will be notified here when someone claims your item or reviews your claim.
                </p>
              </div>
            ) : (
              notifications.map((n) => (
                <div
                  key={n.id}
                  className={`p-3.5 transition-colors ${
                    n.is_read ? 'bg-slate-950/40' : 'bg-indigo-950/25'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    {n.item_image_url ? (
                      <img
                        src={n.item_image_url}
                        alt={n.item_title || 'Item'}
                        className="w-11 h-11 rounded-xl object-cover shrink-0 border border-slate-800"
                      />
                    ) : (
                      <div className="w-11 h-11 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center shrink-0 text-indigo-400">
                        <Package className="w-5 h-5" />
                      </div>
                    )}

                    <div className="flex-1 min-w-0 space-y-1">
                      <div className="flex items-start justify-between gap-2">
                        <p className="text-xs font-semibold text-white leading-snug">
                          {n.message}
                        </p>
                        {!n.is_read && (
                          <span className="w-2 h-2 rounded-full bg-indigo-400 shrink-0 mt-1" />
                        )}
                      </div>

                      {n.item_title && (
                        <p className="text-[11px] text-indigo-300 font-medium truncate">
                          Item: {n.item_title}
                        </p>
                      )}

                      {n.notification_type === 'CLAIM_SUBMITTED' && n.claim_proof_description && (
                        <p className="text-[11px] text-slate-300 bg-slate-900/80 border border-slate-800 rounded-lg px-2 py-1 line-clamp-2">
                          <span className="text-indigo-300 font-semibold">Security Answer: </span>
                          {n.claim_proof_description}
                        </p>
                      )}

                      {n.actor_name && (
                        <p className="text-[11px] text-slate-400 flex items-center gap-1 flex-wrap">
                          <UserIcon className="w-3 h-3 text-slate-500 shrink-0" />
                          <span>{n.actor_name}</span>
                          {n.actor_username && (
                            <span className="text-slate-500">(@{n.actor_username})</span>
                          )}
                          {n.actor_profile?.department && (
                            <span className="text-slate-500">• {n.actor_profile.department}</span>
                          )}
                        </p>
                      )}

                      <div className="flex items-center justify-between gap-2 pt-1">
                        <span className="text-[10px] text-slate-500">
                          {new Date(n.created_at).toLocaleString()}
                        </span>

                        <div className="flex items-center gap-1.5">
                          {!n.is_read && (
                            <button
                              type="button"
                              onClick={() => onMarkRead(n.id)}
                              className="px-2 py-1 rounded-lg text-[10px] font-semibold text-slate-300 bg-slate-800 hover:bg-slate-700 flex items-center gap-1 cursor-pointer"
                            >
                              <Check className="w-3 h-3" />
                              Read
                            </button>
                          )}
                          {n.claim_id && (
                            <button
                              type="button"
                              onClick={() => {
                                setOpen(false);
                                onViewClaim(n);
                              }}
                              className="px-2.5 py-1 rounded-lg text-[10px] font-bold text-white bg-indigo-600 hover:bg-indigo-500 flex items-center gap-1 cursor-pointer"
                            >
                              View Claim Details
                              <ExternalLink className="w-2.5 h-2.5" />
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
};
