class LLMProviderError(Exception):
    pass


class LLMConnectionError(LLMProviderError):
    pass


class LLMTimeoutError(LLMProviderError):
    pass