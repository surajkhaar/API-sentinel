import React, { useEffect, useMemo, useRef, useState } from 'react'
import { Bell, CheckCheck, ChevronDown, Trash2 } from 'lucide-react'
import api from '../api/client'
import Badge from './Badge'

export default function NotificationBell() {
  const [open, setOpen] = useState(false)
  const [notifications, setNotifications] = useState([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const panelRef = useRef(null)

  const loadNotifications = async () => {
    setLoading(true)
    try {
      const [notificationsResponse, countResponse] = await Promise.all([
        api.get('/notifications'),
        api.get('/notifications/unread-count'),
      ])
      setNotifications(notificationsResponse.data || [])
      setUnreadCount(countResponse.data?.count || 0)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadNotifications()
  }, [])

  useEffect(() => {
    const interval = window.setInterval(loadNotifications, 30000)
    return () => window.clearInterval(interval)
  }, [])

  useEffect(() => {
    if (open) {
      loadNotifications()
    }
  }, [open])

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (panelRef.current && !panelRef.current.contains(event.target)) {
        setOpen(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const unreadNotifications = useMemo(() => notifications.filter((notification) => !notification.is_read), [notifications])

  const markRead = async (notificationId) => {
    const response = await api.patch(`/notifications/${notificationId}/read`)
    setNotifications((current) => current.map((notification) => (notification.id === notificationId ? response.data : notification)))
    setUnreadCount((count) => Math.max(0, count - 1))
  }

  const markAllRead = async () => {
    await api.patch('/notifications/read-all')
    setNotifications((current) => current.map((notification) => ({ ...notification, is_read: true })))
    setUnreadCount(0)
  }

  const clearNotifications = async () => {
    await api.delete('/notifications')
    setNotifications([])
    setUnreadCount(0)
    setOpen(false)
  }

  return (
    <div className="relative" ref={panelRef}>
      <button
        onClick={() => setOpen((current) => !current)}
        className="relative grid h-11 w-11 place-items-center rounded-2xl border border-white/10 bg-white/5 text-slate-300 transition hover:bg-white/10"
      >
        <Bell className="h-4 w-4" />
        {unreadCount > 0 ? <span className="absolute right-1 top-1 h-2.5 w-2.5 rounded-full bg-rose-400 ring-2 ring-slate-950" /> : null}
      </button>

      {open ? (
        <div className="absolute right-0 top-14 z-50 w-[min(92vw,28rem)] overflow-hidden rounded-3xl border border-white/10 bg-slate-950 shadow-2xl shadow-black/30">
          <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
            <div>
              <div className="text-sm font-semibold text-white">Notifications</div>
              <div className="text-xs text-slate-400">{unreadCount} unread alert{unreadCount === 1 ? '' : 's'}</div>
            </div>
            <button onClick={markAllRead} className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-200 transition hover:bg-white/10">
              <CheckCheck className="h-3.5 w-3.5" />
              Mark all read
            </button>
          </div>

          <div className="max-h-[28rem] overflow-y-auto">
            {loading ? (
              <div className="px-4 py-8 text-center text-sm text-slate-400">Loading notifications...</div>
            ) : notifications.length ? (
              <div className="divide-y divide-white/10">
                {notifications.map((notification) => (
                  <button
                    key={notification.id}
                    onClick={() => markRead(notification.id)}
                    className={`flex w-full items-start gap-3 px-4 py-4 text-left transition hover:bg-white/5 ${notification.is_read ? 'opacity-70' : ''}`}
                  >
                    <span className={`mt-1 h-2.5 w-2.5 rounded-full ${notification.is_read ? 'bg-slate-600' : notification.severity === 'critical' ? 'bg-rose-400' : 'bg-amber-400'}`} />
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-white">{notification.title}</span>
                        <Badge tone={notification.severity === 'critical' ? 'danger' : notification.severity === 'warning' ? 'warning' : 'info'}>{notification.severity}</Badge>
                      </div>
                      <p className="mt-1 text-sm text-slate-400">{notification.message}</p>
                      <div className="mt-2 text-xs text-slate-500">{new Date(notification.created_at).toLocaleString()}</div>
                    </div>
                  </button>
                ))}
              </div>
            ) : (
              <div className="px-4 py-10 text-center text-sm text-slate-400">No notifications yet. Monitoring alerts will appear here.</div>
            )}
          </div>

          <div className="flex items-center justify-between border-t border-white/10 px-4 py-3 text-xs text-slate-400">
            <span>{unreadNotifications.length} unread</span>
            <button onClick={clearNotifications} className="inline-flex items-center gap-2 text-rose-300 transition hover:text-rose-200">
              <Trash2 className="h-3.5 w-3.5" />
              Clear
            </button>
          </div>
        </div>
      ) : null}
    </div>
  )
}
