# @author: YuZhangWang
# @date: 2022-02-13 17:32:16
# @link: https://yuzhang.wang/

# 抓取Top排名100名的电影名称，简介以及其他信息
import requests
import lxml.etree


# header = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/79.0.3945.130 Safari/537.36"}


# 获取页面的html并返回
def GetHtmlTree(UrlValue):
    Resp = requests.get(UrlValue).text
    RespTree = lxml.etree.HTML(Resp)
    return RespTree


# 获取初始页的电影链接
def GetMovieLink(RespTree):
    NamesValue = RespTree.xpath('//div[@class="mov_con"]//h2/a/text()')
    LinksValue = RespTree.xpath('//div[@class="mov_con"]//h2/a/@href')
    DirectorValue = RespTree.xpath('//div[@class="mov_con"]//p[1]/a/text()')
    Performer1Value = RespTree.xpath('//div[@class="mov_con"]//p[2]/a[1]/text()')
    Performer2Value = RespTree.xpath('//div[@class="mov_con"]//p[2]/a[2]/text()')
    Type1Value = RespTree.xpath('//div[@class="mov_con"]//p[3]/span/a[1]/text()')
    Type2Value = RespTree.xpath('//div[@class="mov_con"]//p[3]/span/a[2]/text()')
    IntroduceValue = RespTree.xpath('//div[@class="mov_con"]//p[@class="mt3"]/text()')
    Score1Value = RespTree.xpath('//div[@class="mov_point"]//b/span[1]/text()')
    Score2Value = RespTree.xpath('//div[@class="mov_point"]//b/span[2]/text()')
    return (
        LinksValue,
        NamesValue,
        DirectorValue,
        Performer1Value,
        Performer2Value,
        IntroduceValue,
        Type1Value,
        Type2Value,
        Score1Value,
        Score2Value,
    )


# global headers
UrlValue = "http://www.mtime.com/top/movie/top100/"
RespTree = GetHtmlTree(UrlValue)
(
    LinksValue,
    NamesValue,
    DirectorValue,
    Performer1Value,
    Performer2Value,
    IntroduceValue,
    Type1Value,
    Type2Value,
    Score1Value,
    Score2Value,
) = GetMovieLink(RespTree)

for Index in range(len(NamesValue)):
    print(NamesValue[Index])
    print(LinksValue[Index])
    print("导演:" + DirectorValue[Index])
    print("主演:" + Performer1Value[Index] + " " + Performer2Value[Index])
    print("类型:" + Type1Value[Index] + "/" + Type2Value[Index])
    print("简介:" + IntroduceValue[Index])
    print("评分:" + Score1Value[Index] + Score2Value[Index])
