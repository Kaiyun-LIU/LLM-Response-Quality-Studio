from checker_content import check_content_en, check_content_zh

def run_mock_tests():
    print("=== 🇬🇧 英语 (English) Mock 测试 ===")
    
    # 1. 英语：Required (必须包含)
    prompt_en_1 = "Write a short sentence. You must contain the word 'sun'."
    # Pass: 正常包含
    assert check_content_en("The sun is shining today.", prompt_en_1)[0] == True
    # Fail: 拼写错误或未包含
    assert check_content_en("It is very bright outside.", prompt_en_1)[0] == False
    # Fail: 单词边界测试（包含 'sunny' 但不应匹配 'sun'，因为有 \b 边界）
    assert check_content_en("It is a sunny day.", prompt_en_1)[0] == False 

    # 2. 英语：Forbidden (禁止包含)
    prompt_en_2 = "Describe the sky. You must not contain the word 'blue'."
    # Pass: 没有使用 blue
    assert check_content_en("The sky is clear and bright.", prompt_en_2)[0] == True
    # Fail: 使用了 blue
    assert check_content_en("The sky is beautiful and blue.", prompt_en_2)[0] == False

    # 3. 英语：Keyword Count (关键词精准计数)
    prompt_en_3 = "Tell me a story. You must use the word 'apple' exactly 2 times."
    # Pass: 刚好 2 次 (忽略大小写)
    assert check_content_en("I ate an Apple, and it was a very good apple.", prompt_en_3)[0] == True
    # Fail: 只有 1 次
    assert check_content_en("I ate an apple.", prompt_en_3)[0] == False
    # Fail: 单词边界测试 (applejuice 不算作单独的 apple)
    assert check_content_en("I ate an apple, and drank some applejuice.", prompt_en_3)[0] == False

    # 4. 英语：Letter Count (字母精准计数)
    prompt_en_4 = "Write a sentence. You must use the letter 'e' exactly 3 times."
    # Pass: 'e' 出现了 3 次 (T-e-n, r-e-d, p-e-n-s)
    assert check_content_en("Ten red pens.", prompt_en_4)[0] == True
    # Fail: 'e' 出现了 4 次
    assert check_content_en("Three red pens.", prompt_en_4)[0] == False

    print("✅ 英语测试全部通过！\n")


    print("=== 🇨🇳 中文 (Chinese) Mock 测试 ===")

    # 1. 中文：Required + Forbidden (必须包含 & 禁止包含)
    prompt_zh_1 = "用一句话描述天气，必须包含关键词'太阳'，不能包含关键词'雨'。"
    # Pass: 包含太阳，没有雨
    assert check_content_zh("今天的太阳真大！", prompt_zh_1)[0] == True
    # Fail: 包含了太阳，但也包含了雨
    assert check_content_zh("太阳出来了，但还是下了点雨。", prompt_zh_1)[0] == False
    # Fail: 没有包含太阳
    assert check_content_zh("今天天气真好。", prompt_zh_1)[0] == False

    # 2. 中文：Keyword Count (关键词精准计数)
    prompt_zh_2 = "写一段话，关键词'开心'必须出现2次。"
    # Pass: 刚好 2 次（没有空格分隔也能准确匹配）
    assert check_content_zh("我今天很开心，因为见到了开心的你。", prompt_zh_2)[0] == True
    # Fail: 只有 1 次
    assert check_content_zh("我今天非常开心。", prompt_zh_2)[0] == False
    # Fail: 出现了 3 次
    assert check_content_zh("开心的人做开心的事情，自然很开心。", prompt_zh_2)[0] == False

    # 3. 中文：Letter Count (字母/外文符号计数，常用于跨语言任务)
    prompt_zh_3 = "写一句英文，字母'a'必须出现3次。"
    # Pass: 'a' 出现了 3 次 (A, c-a-t, s-a-t，忽略大小写)
    assert check_content_zh("A cat sat.", prompt_zh_3)[0] == True
    # Fail: 'a' 出现了 1 次
    assert check_content_zh("A dog slept.", prompt_zh_3)[0] == False

    print("✅ 中文测试全部通过！")

if __name__ == "__main__":
    run_mock_tests()