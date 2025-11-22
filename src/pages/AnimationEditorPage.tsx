import { useState } from 'react'
import { ArrowLeft, Play, Pause, Volume2, Mic, Download, Share2 } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAppStore } from '../store/appStore'
import { toast } from 'sonner'

export default function AnimationEditorPage() {
  const navigate = useNavigate()
  const { currentImage, storyScript, setStoryScript } = useAppStore()
  const [isPlaying, setIsPlaying] = useState(false)
  const [currentScene, setCurrentScene] = useState(0)
  const [isRecording, setIsRecording] = useState(false)

  // 模拟生成分镜脚本
  const generateStoryScript = () => {
    const mockScript = [
      {
        id: '1',
        scene: '阳光明媚的早晨，小猫在草地上玩耍',
        narration: '这是一个美好的早晨，小猫在绿色的草地上开心地玩耍着。',
        duration: 3
      },
      {
        id: '2',
        scene: '小鸟飞过来，和小猫打招呼',
        narration: '这时，一只可爱的小鸟飞了过来，它热情地向小猫打招呼。',
        duration: 3
      },
      {
        id: '3',
        scene: '它们成为了好朋友，一起快乐地游戏',
        narration: '小猫和小鸟成为了最好的朋友，它们在美丽的自然中快乐地游戏。',
        duration: 4
      }
    ]
    setStoryScript(mockScript)
    toast.success('分镜脚本生成成功！')
  }

  const handlePlay = () => {
    setIsPlaying(!isPlaying)
    if (!isPlaying) {
      // 模拟播放动画
      const timer = setInterval(() => {
        setCurrentScene(prev => {
          if (prev >= storyScript.length - 1) {
            setIsPlaying(false)
            clearInterval(timer)
            return 0
          }
          return prev + 1
        })
      }, 3000)
    }
  }

  const handleRecord = () => {
    setIsRecording(!isRecording)
    if (!isRecording) {
      toast.success('开始录音...')
      // 模拟录音
      setTimeout(() => {
        setIsRecording(false)
        toast.success('录音完成！')
      }, 5000)
    }
  }

  const handleExport = () => {
    toast.success('正在生成动画视频...')
    setTimeout(() => {
      toast.success('动画生成成功！')
      navigate('/gallery')
    }, 2000)
  }

  return (
    <div className="min-h-screen p-4">
      {/* Header */}
      <header className="flex items-center mb-6">
        <button 
          onClick={() => navigate('/recognition')}
          className="p-2 hover:bg-gray-100 rounded-full"
        >
          <ArrowLeft className="w-6 h-6" />
        </button>
        <h1 className="text-xl font-semibold ml-4">动画编辑器</h1>
      </header>

      <div className="max-w-4xl mx-auto">
        <div className="grid lg:grid-cols-2 gap-6">
          {/* Preview Section */}
          <div className="bg-white rounded-xl p-6 shadow-lg">
            <h2 className="text-lg font-semibold mb-4">动画预览</h2>
            
            {currentImage && (
              <div className="relative mb-4">
                <img
                  src={currentImage}
                  alt="Animation Preview"
                  className="w-full h-64 object-contain rounded-lg bg-gray-100"
                />
                <div className="absolute inset-0 bg-black bg-opacity-20 rounded-lg flex items-center justify-center">
                  <div className="bg-white rounded-lg p-4 max-w-xs">
                    <p className="text-sm text-gray-800">
                      {storyScript[currentScene]?.scene || '点击播放查看动画效果'}
                    </p>
                  </div>
                </div>
              </div>
            )}

            {/* Playback Controls */}
            <div className="flex items-center justify-center space-x-4 mb-4">
              <button
                onClick={handlePlay}
                className="bg-orange-500 text-white p-3 rounded-full hover:bg-orange-600 transition-colors"
              >
                {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
              </button>
              <button className="bg-blue-500 text-white p-2 rounded-full hover:bg-blue-600 transition-colors">
                <Volume2 className="w-5 h-5" />
              </button>
            </div>

            {/* Scene Timeline */}
            <div className="mb-4">
              <h3 className="text-sm font-medium text-gray-700 mb-2">分镜时间轴</h3>
              <div className="flex space-x-2">
                {storyScript.map((scene, index) => (
                  <div
                    key={scene.id}
                    className={`flex-1 h-2 rounded-full cursor-pointer transition-colors ${
                      index === currentScene ? 'bg-orange-500' : 'bg-gray-200'
                    }`}
                    onClick={() => setCurrentScene(index)}
                  />
                ))}
              </div>
            </div>
          </div>

          {/* Script Editor */}
          <div className="bg-white rounded-xl p-6 shadow-lg">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold">分镜脚本</h2>
              <button
                onClick={generateStoryScript}
                className="bg-green-500 text-white px-4 py-2 rounded-lg text-sm hover:bg-green-600 transition-colors"
              >
                重新生成
              </button>
            </div>

            <div className="space-y-4 mb-6">
              {storyScript.map((scene, index) => (
                <div
                  key={scene.id}
                  className={`p-4 rounded-lg border-2 cursor-pointer transition-colors ${
                    index === currentScene
                      ? 'border-orange-500 bg-orange-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                  onClick={() => setCurrentScene(index)}
                >
                  <div className="flex justify-between items-start mb-2">
                    <span className="text-sm font-medium text-gray-500">场景 {index + 1}</span>
                    <span className="text-xs text-gray-400">{scene.duration}s</span>
                  </div>
                  <p className="text-sm text-gray-800 mb-2">{scene.scene}</p>
                  <p className="text-xs text-gray-600 italic">{scene.narration}</p>
                </div>
              ))}
            </div>

            {/* Narration Recording */}
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-2">配音录制</h3>
              <div className="flex space-x-2">
                <button
                  onClick={handleRecord}
                  className={`flex-1 flex items-center justify-center py-2 rounded-lg transition-colors ${
                    isRecording
                      ? 'bg-red-500 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  <Mic className="w-4 h-4 mr-2" />
                  {isRecording ? '录音中...' : '开始录音'}
                </button>
              </div>
            </div>

            {/* Export Options */}
            <div className="flex space-x-3">
              <button
                onClick={handleExport}
                className="flex-1 bg-gradient-to-r from-orange-500 to-pink-500 text-white py-3 rounded-lg font-semibold shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200 flex items-center justify-center"
              >
                <Download className="w-5 h-5 mr-2" />
                生成动画
              </button>
              <button className="bg-blue-500 text-white p-3 rounded-lg hover:bg-blue-600 transition-colors">
                <Share2 className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}