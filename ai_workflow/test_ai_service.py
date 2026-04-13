import os

# 设置环境变量
os.environ["LLM_API_KEY"] = "sk-8017d0ad72f14e4b872974de29cbc427"
os.environ["LLM_BASE_URL"] = "https://dashscope.aliyuncs.com/compatible-mode/v1"
os.environ["LLM_MODEL_ID"] = "qwen-plus"

from hello_agents import SimpleAgent, HelloAgentsLLM, ToolRegistry


class AIService:
    """AI服务"""
    
    def __init__(self):
        # 初始化LLM
        self.llm = HelloAgentsLLM()
        
        # 创建工具注册表
        self.registry = ToolRegistry()
        
        # 注册注意力分析工具
        def analyze_attention_tool(input_text):
            """分析注意力数据"""
            result = {
                "average_intensity": 0.75,
                "peak_times": ["09:00", "14:00", "16:00"],
                "recommendations": ["在上午9点安排重要任务", "下午2点后适当休息"]
            }
            return str(result)
        
        # 注册任务建议工具
        def suggest_task_tool(input_text):
            """生成任务建议"""
            result = {
                "suggestions": ["分解任务为小步骤", "优先处理核心功能"],
                "estimated_time": 60,
                "optimal_time": "2023-07-01T14:00:00"
            }
            return str(result)
        
        # 注册任务拆分工具
        def split_task_tool(input_text):
            """拆分任务"""
            result = {
                "subtasks": [
                    {
                        "title": "查看学习资料",
                        "description": "浏览相关文档和教程",
                        "estimated_time": 30
                    },
                    {
                        "title": "制定学习计划",
                        "description": "根据学习目标制定详细计划",
                        "estimated_time": 15
                    },
                    {
                        "title": "开始学习第一个主题",
                        "description": "专注学习第一个核心概念",
                        "estimated_time": 45
                    },
                    {
                        "title": "练习和巩固",
                        "description": "通过练习加深理解",
                        "estimated_time": 30
                    }
                ]
            }
            return str(result)
        
        # 注册工具
        self.registry.register_function("attention_analyzer", "分析用户注意力数据，提供洞察和建议", analyze_attention_tool)
        self.registry.register_function("task_suggester", "基于任务和上下文提供工作流建议", suggest_task_tool)
        self.registry.register_function("task_splitter", "将模糊任务拆分为可启动的具体动作", split_task_tool)
        
        # 创建Agent
        self.agent = SimpleAgent(
            "attention_manager",
            self.llm,
            tool_registry=self.registry,
            system_prompt="你是一位专业的注意力管理助手，负责分析用户注意力数据、拆分任务为具体动作并提供个性化的工作流建议。\n\n你可以使用以下工具：\n- attention_analyzer: 分析用户注意力数据，提供洞察和建议\n- task_suggester: 基于任务和上下文提供工作流建议\n- task_splitter: 将模糊任务拆分为可启动的具体动作\n\n请根据用户的问题，选择合适的工具来完成任务。"
        )
    
    def analyze_attention(self, data):
        """分析注意力数据"""
        response = self.agent.run(f"分析以下注意力数据：{data}")
        return response
    
    def generate_task_suggestions(self, task, context):
        """生成任务建议"""
        response = self.agent.run(f"为任务 '{task}' 生成建议，上下文：{context}")
        return response
    
    def split_task(self, description):
        """拆分任务"""
        response = self.agent.run(f"拆分任务：{description}")
        return response


def test_attention_analysis():
    """测试注意力分析功能"""
    try:
        ai_service = AIService()
        
        # 模拟注意力数据
        attention_data = """
        {
            "records": [
                {"time": "09:00", "intensity": 0.9, "duration": 30, "activity": "coding"},
                {"time": "10:00", "intensity": 0.7, "duration": 25, "activity": "coding"},
                {"time": "14:00", "intensity": 0.8, "duration": 35, "activity": "reading"},
                {"time": "16:00", "intensity": 0.85, "duration": 40, "activity": "meeting"}
            ]
        }
        """
        
        result = ai_service.analyze_attention(attention_data)
        print("注意力分析结果:")
        print(result)
    except Exception as e:
        print(f"注意力分析测试失败: {e}")
        print("提示: 请在.env文件中配置真实的OpenAI API密钥")
    finally:
        print()


def test_task_suggestion():
    """测试任务建议功能"""
    try:
        ai_service = AIService()
        
        task = "完成项目报告"
        context = "明天是截止日期，需要包含数据分析和结论"
        
        result = ai_service.generate_task_suggestions(task, context)
        print("任务建议结果:")
        print(result)
    except Exception as e:
        print(f"任务建议测试失败: {e}")
        print("提示: 请在.env文件中配置真实的OpenAI API密钥")
    finally:
        print()


def test_task_split():
    """测试任务拆分功能"""
    try:
        ai_service = AIService()
        
        task_description = "我要学习Python"
        
        result = ai_service.split_task(task_description)
        print("任务拆分结果:")
        print(result)
    except Exception as e:
        print(f"任务拆分测试失败: {e}")
        print("提示: 请在.env文件中配置真实的OpenAI API密钥")
    finally:
        print()


if __name__ == "__main__":
    print("=== 测试AI工作流功能 ===")
    print()
    
    test_attention_analysis()
    test_task_suggestion()
    test_task_split()
    
    print("=== 测试完成 ===")
    print("注意: 若测试失败，请在.env文件中配置真实的OpenAI API密钥")