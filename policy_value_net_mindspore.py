# policy_value_net_mindspore.py
# -*- coding: utf-8 -*-

import numpy as np
import mindspore
import mindspore.nn as nn
import mindspore.ops as ops
from mindspore import Tensor, context

# 设置运行设备，如果是CPU环境改为 'CPU'
context.set_context(mode=context.GRAPH_MODE, device_target="CPU")

class Net(nn.Cell):
    """
    基于 MindSpore 的策略价值网络 (Policy-Value Network)
    输入: 棋盘状态 (Batch, 4, Height, Width)
    输出: 
        1. 动作概率 (Policy): 每个落子点的概率
        2. 局势打分 (Value): 当前胜率预估
    """
    def __init__(self, board_width, board_height):
        super(Net, self).__init__()
        self.board_width = board_width
        self.board_height = board_height

        # --- 公共卷积层 ---
        # 输入通道4：(己方棋子, 对方棋子, 上一步位置, 当前回合颜色)
        self.conv1 = nn.Conv2d(in_channels=4, out_channels=32, kernel_size=3, pad_mode='same')
        self.relu = nn.ReLU()
        self.conv2 = nn.Conv2d(in_channels=32, out_channels=64, kernel_size=3, pad_mode='same')
        self.conv3 = nn.Conv2d(in_channels=64, out_channels=128, kernel_size=3, pad_mode='same')

        # --- 动作分支 (Action/Policy Head) ---
        self.act_conv1 = nn.Conv2d(in_channels=128, out_channels=4, kernel_size=1, pad_mode='same')
        self.act_fc1 = nn.Dense(in_channels=4 * board_width * board_height, 
                                out_channels=board_width * board_height)
        # 这里的 LogSoftmax 用于输出概率分布
        self.log_softmax = nn.LogSoftmax(axis=1)

        # --- 价值分支 (Value Head) ---
        self.val_conv1 = nn.Conv2d(in_channels=128, out_channels=2, kernel_size=1, pad_mode='same')
        self.val_fc1 = nn.Dense(in_channels=2 * board_width * board_height, out_channels=64)
        self.val_fc2 = nn.Dense(in_channels=64, out_channels=1)
        self.tanh = nn.Tanh()
        
        # 扁平化操作
        self.flatten = nn.Flatten()

    def construct(self, x):
        # 公共层前向传播
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))

        # 动作分支 (计算落子概率)
        x_act = self.relu(self.act_conv1(x))
        x_act = self.flatten(x_act)
        x_act = self.act_fc1(x_act)
        x_act = self.log_softmax(x_act)

        # 价值分支 (计算当前胜率)
        x_val = self.relu(self.val_conv1(x))
        x_val = self.flatten(x_val)
        x_val = self.relu(self.val_fc1(x_val))
        x_val = self.tanh(self.val_fc2(x_val))

        return x_act, x_val

class PolicyValueNet():
    """
    网络接口类，用于与游戏逻辑交互
    """
    def __init__(self, board_width, board_height, model_file=None):
        self.board_width = board_width
        self.board_height = board_height
        self.network = Net(board_width, board_height)
        
        # 如果有训练好的模型文件，可以在这里加载
        if model_file:
            param_dict = mindspore.load_checkpoint(model_file)
            mindspore.load_param_into_net(self.network, param_dict)

    def policy_value_fn(self, board):
        """
        输入: board 对象
        输出: (action, probability) 列表, value
        """
        # 获取合法的落子位置
        legal_positions = board.availables
        
        # 获取当前棋盘状态并转换为 Tensor
        # 注意：这里假设 board.current_state() 返回的是 numpy array
        current_state = np.ascontiguousarray(board.current_state().reshape(
                -1, 4, self.board_width, self.board_height))
        
        # 将 numpy 转为 MindSpore Tensor
        mindspore_tensor = Tensor(current_state, mindspore.float32)
        
        # 执行预测
        log_act_probs, value = self.network(mindspore_tensor)
        
        # 处理输出数据
        act_probs = np.exp(log_act_probs.asnumpy().flatten())
        value = value.asnumpy()[0][0]
        
        # 只返回合法落子点的概率
        act_probs_zip = zip(legal_positions, act_probs[legal_positions])
        return act_probs_zip, value