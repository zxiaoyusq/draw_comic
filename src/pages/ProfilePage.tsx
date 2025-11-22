import { useState } from 'react'
import { User, Settings, HelpCircle, LogOut, Star, Palette, Camera } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

export default function ProfilePage() {
  const navigate = useNavigate()
  const [user] = useState({
    name: '家长用户',
    phone: '138****8888',
    memberSince: '2024-01-01',
    totalWorks: 12,
    isPremium: false
  })

  const menuItems = [
    {
      icon: <User className="w-5 h-5" />,
      title: '个人信息',
      description: '查看和编辑个人资料',
      onClick: () => toast.info('个人信息功能开发中')
    },
    {
      icon: <Star className="w-5 h-5" />,
      title: '会员中心',
      description: '升级会员享受更多功能',
      onClick: () => toast.info('会员功能开发中')
    },
    {
      icon: <Palette className="w-5 h-5" />,
      title: '我的作品',
      description: '查看所有创作的动画',
      onClick: () => navigate('/gallery')
    },
    {
      icon: <Camera className="w-5 h-5" />,
      title: '创作统计',
      description: '查看创作数据统计',
      onClick: () => toast.info('统计功能开发中')
    },
    {
      icon: <Settings className="w-5 h-5" />,
      title: '设置',
      description: '应用设置和偏好',
      onClick: () => toast.info('设置功能开发中')
    },
    {
      icon: <HelpCircle className="w-5 h-5" />,
      title: '帮助与反馈',
      description: '获取帮助或提交反馈',
      onClick: () => toast.info('帮助功能开发中')
    }
  ]

  const handleLogout = () => {
    toast.success('退出登录成功')
    navigate('/')
  }

  return (
    <div className="min-h-screen p-4">
      {/* Header */}
      <header className="flex items-center mb-6">
        <button 
          onClick={() => navigate('/')}
          className="p-2 hover:bg-gray-100 rounded-full"
        >
          <User className="w-6 h-6" />
        </button>
        <h1 className="text-xl font-semibold ml-4">个人中心</h1>
      </header>

      <div className="max-w-2xl mx-auto space-y-6">
        {/* User Info Card */}
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <div className="flex items-center space-x-4 mb-4">
            <div className="w-16 h-16 bg-gradient-to-r from-orange-400 to-pink-400 rounded-full flex items-center justify-center">
              <User className="w-8 h-8 text-white" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-gray-800">{user.name}</h2>
              <p className="text-gray-600">{user.phone}</p>
              <div className="flex items-center space-x-2 mt-1">
                {user.isPremium ? (
                  <span className="bg-yellow-100 text-yellow-800 text-xs px-2 py-1 rounded-full">
                    VIP会员
                  </span>
                ) : (
                  <span className="bg-gray-100 text-gray-600 text-xs px-2 py-1 rounded-full">
                    普通用户
                  </span>
                )}
              </div>
            </div>
          </div>
          
          <div className="grid grid-cols-2 gap-4 text-center">
            <div className="bg-orange-50 rounded-lg p-3">
              <div className="text-2xl font-bold text-orange-600">{user.totalWorks}</div>
              <div className="text-sm text-gray-600">总作品数</div>
            </div>
            <div className="bg-blue-50 rounded-lg p-3">
              <div className="text-2xl font-bold text-blue-600">
                {Math.floor((Date.now() - new Date(user.memberSince).getTime()) / (1000 * 60 * 60 * 24))}
              </div>
              <div className="text-sm text-gray-600">使用天数</div>
            </div>
          </div>
        </div>

        {/* Menu Items */}
        <div className="bg-white rounded-xl shadow-lg overflow-hidden">
          {menuItems.map((item, index) => (
            <button
              key={index}
              onClick={item.onClick}
              className="w-full flex items-center p-4 hover:bg-gray-50 transition-colors border-b border-gray-100 last:border-b-0"
            >
              <div className="text-orange-500 mr-4">{item.icon}</div>
              <div className="flex-1 text-left">
                <h3 className="font-medium text-gray-800">{item.title}</h3>
                <p className="text-sm text-gray-600">{item.description}</p>
              </div>
              <div className="text-gray-400">›</div>
            </button>
          ))}
        </div>

        {/* Logout Button */}
        <button
          onClick={handleLogout}
          className="w-full bg-red-500 text-white py-3 rounded-lg font-semibold hover:bg-red-600 transition-colors flex items-center justify-center"
        >
          <LogOut className="w-5 h-5 mr-2" />
          退出登录
        </button>
      </div>
    </div>
  )
}