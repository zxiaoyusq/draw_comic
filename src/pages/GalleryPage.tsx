import { useState } from 'react'
import { Play, Download, Share2, Trash2, Grid, List } from 'lucide-react'
import { toast } from 'sonner'

interface AnimationWork {
  id: string
  title: string
  thumbnail: string
  createdAt: string
  duration: number
}

export default function GalleryPage() {
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid')
  const [works] = useState<AnimationWork[]>([
    {
      id: '1',
      title: '小猫的冒险',
      thumbnail: 'https://trae-api-sg.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20cartoon%20cat%20in%20colorful%20garden&image_size=square',
      createdAt: '2024-01-15',
      duration: 15
    },
    {
      id: '2',
      title: '小鸟的家',
      thumbnail: 'https://trae-api-sg.mchost.guru/api/ide/v1/text_to_image?prompt=child%20drawing%20of%20bird%20in%20tree&image_size=square',
      createdAt: '2024-01-14',
      duration: 12
    },
    {
      id: '3',
      title: '彩虹城堡',
      thumbnail: 'https://trae-api-sg.mchost.guru/api/ide/v1/text_to_image?prompt=child%20drawing%20rainbow%20castle&image_size=square',
      createdAt: '2024-01-13',
      duration: 20
    },
    {
      id: '4',
      title: '海底世界',
      thumbnail: 'https://trae-api-sg.mchost.guru/api/ide/v1/text_to_image?prompt=child%20drawing%20underwater%20scene&image_size=square',
      createdAt: '2024-01-12',
      duration: 18
    }
  ])

  const handlePlay = (work: AnimationWork) => {
    toast.success(`播放作品: ${work.title}`)
  }

  const handleDownload = (work: AnimationWork) => {
    toast.success(`下载作品: ${work.title}`)
  }

  const handleShare = (work: AnimationWork) => {
    toast.success(`分享作品: ${work.title}`)
  }

  const handleDelete = (work: AnimationWork) => {
    toast.success(`删除作品: ${work.title}`)
  }

  return (
    <div className="min-h-screen p-4">
      {/* Header */}
      <header className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-800">我的作品</h1>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setViewMode('grid')}
            className={`p-2 rounded-lg transition-colors ${
              viewMode === 'grid' ? 'bg-orange-500 text-white' : 'bg-gray-100 text-gray-600'
            }`}
          >
            <Grid className="w-5 h-5" />
          </button>
          <button
            onClick={() => setViewMode('list')}
            className={`p-2 rounded-lg transition-colors ${
              viewMode === 'list' ? 'bg-orange-500 text-white' : 'bg-gray-100 text-gray-600'
            }`}
          >
            <List className="w-5 h-5" />
          </button>
        </div>
      </header>

      <div className="max-w-6xl mx-auto">
        {viewMode === 'grid' ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {works.map((work) => (
              <div key={work.id} className="bg-white rounded-xl shadow-lg overflow-hidden">
                <div className="aspect-square bg-gradient-to-br from-orange-100 to-pink-100 relative">
                  <img
                    src={work.thumbnail}
                    alt={work.title}
                    className="w-full h-full object-cover"
                  />
                  <div className="absolute inset-0 bg-black bg-opacity-0 hover:bg-opacity-20 transition-all duration-200 flex items-center justify-center">
                    <button
                      onClick={() => handlePlay(work)}
                      className="bg-white bg-opacity-90 p-3 rounded-full opacity-0 hover:opacity-100 transition-opacity"
                    >
                      <Play className="w-6 h-6 text-orange-500" />
                    </button>
                  </div>
                </div>
                <div className="p-4">
                  <h3 className="font-semibold text-gray-800 mb-2">{work.title}</h3>
                  <div className="flex justify-between items-center text-sm text-gray-500 mb-3">
                    <span>{work.createdAt}</span>
                    <span>{work.duration}秒</span>
                  </div>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => handlePlay(work)}
                      className="flex-1 bg-orange-500 text-white py-2 px-3 rounded-lg text-sm hover:bg-orange-600 transition-colors flex items-center justify-center"
                    >
                      <Play className="w-4 h-4 mr-1" />
                      播放
                    </button>
                    <button
                      onClick={() => handleDownload(work)}
                      className="bg-blue-500 text-white p-2 rounded-lg hover:bg-blue-600 transition-colors"
                    >
                      <Download className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleShare(work)}
                      className="bg-green-500 text-white p-2 rounded-lg hover:bg-green-600 transition-colors"
                    >
                      <Share2 className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleDelete(work)}
                      className="bg-red-500 text-white p-2 rounded-lg hover:bg-red-600 transition-colors"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="space-y-4">
            {works.map((work) => (
              <div key={work.id} className="bg-white rounded-xl shadow-lg p-6 flex items-center space-x-4">
                <div className="w-20 h-20 bg-gradient-to-br from-orange-100 to-pink-100 rounded-lg overflow-hidden flex-shrink-0">
                  <img
                    src={work.thumbnail}
                    alt={work.title}
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-800 mb-1">{work.title}</h3>
                  <div className="flex items-center space-x-4 text-sm text-gray-500">
                    <span>{work.createdAt}</span>
                    <span>{work.duration}秒</span>
                  </div>
                </div>
                <div className="flex space-x-2">
                  <button
                    onClick={() => handlePlay(work)}
                    className="bg-orange-500 text-white p-2 rounded-lg hover:bg-orange-600 transition-colors"
                  >
                    <Play className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleDownload(work)}
                    className="bg-blue-500 text-white p-2 rounded-lg hover:bg-blue-600 transition-colors"
                  >
                    <Download className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleShare(work)}
                    className="bg-green-500 text-white p-2 rounded-lg hover:bg-green-600 transition-colors"
                  >
                    <Share2 className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(work)}
                    className="bg-red-500 text-white p-2 rounded-lg hover:bg-red-600 transition-colors"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}